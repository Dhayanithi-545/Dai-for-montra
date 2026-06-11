from typing import TypedDict

from langgraph.graph import StateGraph, END

from app.mcp.client.mcp_client import MCPClient
from app.services.gemini_service import GeminiService
from app.services.trace_service import TraceService
from app.services.tool_validation_service import ToolValidationService
from app.utils.prompt_utils import load_prompt


class AgentState(TypedDict):
    user_query: str
    trace: list

    tool_name: str
    arguments: dict

    tool_result: dict
    response: str

    tool_success: bool
    retry_count: int
    tool_error: str


async def planner_node(state: AgentState):

    TraceService.add_step(
        state["trace"],
        "Planner",
        "Gemini selecting tool"
    )

    available_tools = MCPClient.format_tools_for_planner()

    system_prompt = load_prompt(
        "system_prompt.txt"
    )

    prompt = f"""
You are an MCP tool planner.

IMPORTANT:
- You are NOT a chatbot
- You are NOT a SQL assistant
- NEVER explain anything
- NEVER generate Python code
- NEVER use markdown
- NEVER return prose
- ONLY return STRICT VALID JSON

Knowledge Base:
{system_prompt}

Available MCP Tools:
{available_tools}

Your job:

1. Read the user query
2. Select the BEST tool
3. Generate ALL required arguments
4. Follow MCP schemas exactly
5. ALWAYS include allowed_tables
6. Use proper BigQuery SQL
7. Add LIMIT where appropriate
8. Add Date filter for partitioned tables

Rules:
- Return ONLY JSON
- No explanation
- No markdown
- No python
- No print(query(...))
- No text outside JSON

Example 1:

User:
give sales data for three wheeler vehicle

Response:
{{
    "tool_name": "query",
    "arguments": {{
        "sql": "SELECT * FROM `ticm-qa.EDW_3W_TM.ev_sales_data_v3` LIMIT 10",
        "allowed_tables": [
            "ev_sales_data_v3"
        ],
        "max_results": 10
    }}
}}

Example 2:

User:
tell me last 3 months total odometer for all fleet

Response:
{{
    "tool_name": "query",
    "arguments": {{
        "sql": "SELECT SUM(Distance_Travelled) AS total_distance FROM `ticm-qa.EDW_3W_TM.Daily_Summary_V2` WHERE Date >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 MONTH) LIMIT 1",
        "allowed_tables": [
            "Daily_Summary_V2"
        ],
        "max_results": 1
    }}
}}

User Query:
{state["user_query"]}

Return ONLY valid JSON.
"""

    plan = await GeminiService.generate_json_response(
        prompt
    )

    tool_name = plan.get("tool_name")

    arguments = plan.get(
        "arguments",
        {}
    )

    TraceService.add_step(
        state["trace"],
        "MCP Tool Selected",
        str(tool_name)
    )

    TraceService.add_step(
        state["trace"],
        "MCP Tool Arguments",
        str(arguments)
    )

    return {
        "tool_name": tool_name,
        "arguments": arguments
    }


async def tool_node(state: AgentState):

    validation = (
        ToolValidationService
        .validate_tool_arguments(
            state["tool_name"],
            state["arguments"]
        )
    )

    if not validation["valid"]:

        error_message = validation["message"]

        TraceService.add_step(
            state["trace"],
            "Tool Validation Failed",
            error_message
        )

        return {
            "tool_success": False,
            "tool_error": error_message
        }

    try:

        result = await MCPClient.call_tool(
            state["tool_name"],
            state["arguments"]
        )
        print("\n\n========== MCP RESULT ==========")
        print(result)
        print("================================\n\n")

        result_validation = (
            ToolValidationService
            .validate_tool_result(
                state["tool_name"],
                result
            )
        )

        if not result_validation["valid"]:

            error_message = (
                result_validation["message"]
            )

            TraceService.add_step(
                state["trace"],
                "Tool Warning",
                error_message
            )

            return {
                "tool_success": False,
                "tool_error": error_message
            }

        TraceService.add_step(
            state["trace"],
            "MCP Tool Result",
            f'{state["tool_name"]} → success'
        )

        return {
            "tool_result": result,
            "tool_success": True,
            "tool_error": ""
        }

    except Exception as e:

        error_message = str(e)

        TraceService.add_step(
            state["trace"],
            "MCP Tool Error",
            error_message
        )

        return {
            "tool_success": False,
            "tool_error": error_message
        }


async def repair_query_node(state: AgentState):

    TraceService.add_step(
        state["trace"],
        "Repair Node",
        "Gemini fixing failed query"
    )

    system_prompt = load_prompt(
        "system_prompt.txt"
    )

    prompt = f"""
You are an MCP query repair system.

Knowledge Base:
{system_prompt}

User Query:
{state["user_query"]}

Previous Tool:
{state["tool_name"]}

Previous Arguments:
{state["arguments"]}

Tool Error:
{state["tool_error"]}

Fix the issue.

Return ONLY valid JSON.

Example:

{{
    "tool_name": "query",
    "arguments": {{
        "sql": "SELECT * FROM table LIMIT 10",
        "allowed_tables": ["table"]
    }}
}}
"""

    repaired_plan = (
        await GeminiService
        .generate_json_response(
            prompt
        )
    )

    TraceService.add_step(
        state["trace"],
        "Repaired Tool",
        str(repaired_plan)
    )

    return {
        "tool_name":
            repaired_plan.get(
                "tool_name"
            ),

        "arguments":
            repaired_plan.get(
                "arguments",
                {}
            ),

        "retry_count":
            state.get(
                "retry_count",
                0
            ) + 1
    }


async def response_node(state: AgentState):

    TraceService.add_step(
        state["trace"],
        "Response Generation",
        "Gemini synthesizing response"
    )

    system_prompt = load_prompt(
        "system_prompt.txt"
    )

    if state.get("tool_success"):

        prompt = f"""
{system_prompt}

User Query:
{state["user_query"]}

Tool Result:
{state.get("tool_result", {})}

Generate a concise helpful response.
"""

    else:

        prompt = f"""
{system_prompt}

User Query:
{state["user_query"]}

Tool execution failed.

Error:
{state.get("tool_error", "")}

Explain the issue briefly and suggest next step.
"""

    response = await GeminiService.generate_response(
        prompt
    )

    return {
        "response": response
    }


def should_retry(state: AgentState):

    if state["tool_success"]:
        return "response"

    if state.get("retry_count", 0) >= 1:
        return "response"

    return "repair"


graph = StateGraph(AgentState)

graph.add_node("planner", planner_node)
graph.add_node("tool", tool_node)
graph.add_node("repair", repair_query_node)
graph.add_node("response", response_node)

graph.set_entry_point("planner")

graph.add_edge(
    "planner",
    "tool"
)

graph.add_conditional_edges(
    "tool",
    should_retry,
    {
        "response": "response",
        "repair": "repair"
    }
)

graph.add_edge(
    "repair",
    "tool"
)

graph.add_edge(
    "response",
    END
)

agent_graph = graph.compile()
