"""Losant MCP Server."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import LosantClient, LosantAPIError
from .schemas import (
    ListDevicesInput,
    GetDeviceInput,
    GetDeviceDataInput,
    SendDeviceCommandInput,
    GetApplicationInput,
    ListExperiencesInput,
    ListDashboardsInput,
    ListDataTablesInput,
)


APP_NAME = "losant-mcp"
server = Server(APP_NAME)


def _check_command_enabled() -> tuple[bool, str | None]:
    enabled = os.environ.get("LOSANT_ALLOW_COMMAND", "false")
    if enabled.lower() != "true":
        return False, "command_disabled"
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="list_devices", description="List all devices in the operator's Losant application. Standard read path for inventorying the connected-device surface.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Default 50"}}, "required": []}),
        Tool(name="get_device", description="Get full metadata for a single device by id, including current state, firmware version, last-seen timestamp.", inputSchema={"type": "object", "properties": {"device_id": {"type": "string", "minLength": 1}}, "required": ["device_id"]}),
        Tool(name="get_device_data", description="Read recent telemetry data points from a device. Used by an agent inspecting current sensor state or recent device history.", inputSchema={"type": "object", "properties": {"device_id": {"type": "string", "minLength": 1}, "limit": {"type": "integer", "minimum": 1, "maximum": 1000, "description": "Default 100"}, "attributes": {"type": "array", "items": {"type": "string"}, "description": "Optional list of attribute names to filter"}}, "required": ["device_id"]}),
        Tool(name="send_device_command", description="Send a named command to a device. The device firmware decides what to do with it. Gated by LOSANT_ALLOW_COMMAND=true because commands can trigger real physical-device actions.", inputSchema={"type": "object", "properties": {"device_id": {"type": "string", "minLength": 1}, "name": {"type": "string", "minLength": 1}, "payload": {"type": "object"}}, "required": ["device_id", "name"]}),
        Tool(name="get_application", description="Read the operator's Losant application metadata.", inputSchema={"type": "object", "properties": {}, "required": []}),
        Tool(name="list_experiences", description="Inventory experience views (custom dashboards built in Losant).", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_dashboards", description="List Losant dashboards accessible to the operator.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_data_tables", description="Inventory data tables in the operator's application. Data tables store ancillary structured data alongside device telemetry.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = LosantClient()
    try:
        if name == "list_devices":
            validated = ListDevicesInput(**arguments)
            result = await client.list_devices(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_device":
            validated = GetDeviceInput(**arguments)
            result = await client.get_device(device_id=validated.device_id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_device_data":
            validated = GetDeviceDataInput(**arguments)
            result = await client.get_device_data(device_id=validated.device_id, limit=validated.limit, attributes=validated.attributes)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "send_device_command":
            enabled, error = _check_command_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "LOSANT_ALLOW_COMMAND must be set to 'true' to enable device commands."}))]
            validated = SendDeviceCommandInput(**arguments)
            result = await client.send_device_command(device_id=validated.device_id, command_name=validated.name, payload=validated.payload)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_application":
            _ = GetApplicationInput(**arguments)
            result = await client.get_application()
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_experiences":
            validated = ListExperiencesInput(**arguments)
            result = await client.list_experiences(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_dashboards":
            validated = ListDashboardsInput(**arguments)
            result = await client.list_dashboards(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_data_tables":
            validated = ListDataTablesInput(**arguments)
            result = await client.list_data_tables(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except LosantAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": "losant_api_error", "status_code": e.status_code, "message": e.message}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
