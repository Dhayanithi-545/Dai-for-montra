 # Chat api endpoint implementation
import json
import logging

from fastapi import APIRouter
from pydantic import BaseModel

from app.graph.agent_graph import agent_graph
from app.mcp.client.mcp_client import MCPClient
from app.services.memory_service import MemoryService
from app.services.trace_service import TraceService
from app.services.visualization_service import VisualizationService


router = APIRouter()
logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    message: str


@router.post("/")
async def chat(request: ChatRequest):

    trace = TraceService.initialize()

    TraceService.add_step(
        trace,
        "MCP Connection",
        MCPClient.get_connection_info()
    )

    TraceService.add_step(
        trace,
        "MCP Tools Available",
        MCPClient.get_tools_summary()
    )

    await MemoryService.save_context(
        query=request.message
    )

    initial_state = {
        "user_query": request.message,
        "trace": trace,

        "tool_name": "",
        "arguments": {},

        "tool_result": {},
        "response": "",

        "tool_success": False,
        "retry_count": 0,
        "tool_error": ""
    }

    result = await agent_graph.ainvoke(
        initial_state
    )

    tool_outputs = []

    if result.get("tool_success"):

        tool_outputs.append(
            {
                "tool_name":
                    result.get(
                        "tool_name"
                    ),

                "arguments":
                    result.get(
                        "arguments",
                        {}
                    ),

                "result":
                    result.get(
                        "tool_result",
                        {}
                    )
            }
        )

        TraceService.add_step(
            trace,
            "Tool Results",
            f"{len(tool_outputs)} successful tool calls"
        )

    widgets = (
        VisualizationService
        .generate_widgets(
            tool_outputs,
            {}
        )
    )

    insights = (
        VisualizationService
        .generate_insights(
            tool_outputs,
            {}
        )
    )
    print(tool_outputs)

    return {
        "type": "analytics_response",
        "trace": result["trace"],
        "tools_used": tool_outputs,
        "response": result["response"],
        "summary": result["response"],
        "widgets": widgets,
        "insights": insights,
    }
