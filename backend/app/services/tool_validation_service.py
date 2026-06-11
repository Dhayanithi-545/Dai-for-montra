from app.mcp.client.mcp_client import MCPClient


class ToolValidationService:

    @classmethod
    def validate_tool_arguments(
        cls,
        tool_name: str,
        arguments: dict
    ) -> dict:
        """
        Validate tool arguments against
        MCP input schema.
        """

        tools = MCPClient.get_tools()

        tool = next(
            (
                t for t in tools
                if t.name == tool_name
            ),
            None
        )

        if not tool:

            return {
                "valid": False,
                "message":
                (
                    f"Unknown tool: "
                    f"{tool_name}"
                )
            }

        schema = (
            tool.inputSchema
            or {}
        )

        required_fields = schema.get(
            "required",
            []
        )

        missing_fields = [
            field
            for field in required_fields
            if field not in arguments
        ]

        if missing_fields:

            return {
                "valid": False,
                "message":
                (
                    "Missing required arguments: "
                    f"{', '.join(missing_fields)}"
                )
            }

        return {
            "valid": True,
            "message": None
        }

    @classmethod
    def validate_tool_result(
        cls,
        tool_name: str,
        result: dict
    ):

        if not result:

            return {
                "valid": False,
                "message":
                (
                    "Tool returned "
                    "empty result."
                )
            }

        if result.get("error"):

            return {
                "valid": False,
                "message":
                result["error"]
            }

        return {
            "valid": True,
            "message": None
        }
