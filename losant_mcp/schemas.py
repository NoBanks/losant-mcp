"""Pydantic schemas for Losant MCP server."""

from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, Field


class ListDevicesInput(BaseModel):
    """Input schema for list_devices tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of devices to return")] = 50


class GetDeviceInput(BaseModel):
    """Input schema for get_device tool."""

    model_config = {"extra": "forbid"}

    device_id: Annotated[str, Field(min_length=1, description="The unique device identifier")]


class GetDeviceDataInput(BaseModel):
    """Input schema for get_device_data tool."""

    model_config = {"extra": "forbid"}

    device_id: Annotated[str, Field(min_length=1, description="The unique device identifier")]
    limit: Annotated[int, Field(ge=1, le=10000, description="Maximum number of data points to return")] = 100
    attributes: Annotated[
        Optional[list[str]],
        Field(description="Optional list of attribute names to filter data points")
    ] = None


class SendDeviceCommandInput(BaseModel):
    """Input schema for send_device_command tool."""

    model_config = {"extra": "forbid"}

    device_id: Annotated[str, Field(min_length=1, description="The unique device identifier")]
    name: Annotated[str, Field(min_length=1, description="The command name to send to the device")]
    payload: Annotated[
        Optional[dict],
        Field(description="Optional JSON payload to send with the command")
    ] = None


class GetApplicationInput(BaseModel):
    """Input schema for get_application tool."""

    model_config = {"extra": "forbid"}

    pass


class ListExperiencesInput(BaseModel):
    """Input schema for list_experiences tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of experience views to return")] = 50


class ListDashboardsInput(BaseModel):
    """Input schema for list_dashboards tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of dashboards to return")] = 50


class ListDataTablesInput(BaseModel):
    """Input schema for list_data_tables tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of data tables to return")] = 50
