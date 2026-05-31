"""Smoke tests for losant-mcp."""

import os
from unittest.mock import patch

import pytest

from losant_mcp.schemas import (
    ListDevicesInput,
    GetDeviceInput,
    GetDeviceDataInput,
    SendDeviceCommandInput,
    GetApplicationInput,
    ListExperiencesInput,
    ListDashboardsInput,
    ListDataTablesInput,
)
from losant_mcp.server import _check_command_enabled, list_tools
from losant_mcp.client import LosantClient, LosantAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("LOSANT_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"list_devices", "get_device", "get_device_data", "send_device_command", "get_application", "list_experiences", "list_dashboards", "list_data_tables"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 20


def test_list_devices_default():
    inp = ListDevicesInput()
    assert inp.limit == 50


def test_get_device_valid():
    inp = GetDeviceInput(device_id="dev-abc-123")
    assert inp.device_id == "dev-abc-123"


def test_get_device_rejects_empty():
    with pytest.raises(Exception):
        GetDeviceInput(device_id="")


def test_get_device_data_default_limit():
    inp = GetDeviceDataInput(device_id="dev-x")
    assert inp.limit == 100


def test_send_device_command_minimal():
    inp = SendDeviceCommandInput(device_id="dev-x", name="restart")
    assert inp.name == "restart"
    assert inp.payload is None


def test_send_device_command_with_payload():
    inp = SendDeviceCommandInput(device_id="dev-x", name="set_threshold", payload={"value": 72})
    assert inp.payload == {"value": 72}


def test_send_device_command_rejects_empty_name():
    with pytest.raises(Exception):
        SendDeviceCommandInput(device_id="dev-x", name="")


def test_get_application_empty():
    assert GetApplicationInput() is not None


def test_list_experiences_default():
    assert ListExperiencesInput().limit == 50


def test_list_dashboards_default():
    assert ListDashboardsInput().limit == 50


def test_list_data_tables_default():
    assert ListDataTablesInput().limit == 50


def test_command_gate_disabled_default():
    enabled, err = _check_command_enabled()
    assert enabled is False
    assert err == "command_disabled"


def test_command_gate_enables_with_env():
    with patch.dict(os.environ, {"LOSANT_ALLOW_COMMAND": "true"}):
        enabled, err = _check_command_enabled()
        assert enabled is True
        assert err is None


def test_client_raises_if_api_key_missing():
    with patch.dict(os.environ, {"LOSANT_APPLICATION_ID": "app-1"}, clear=True):
        with pytest.raises(ValueError, match="LOSANT_API_KEY"):
            LosantClient()


def test_client_raises_if_application_id_missing():
    with patch.dict(os.environ, {"LOSANT_API_KEY": "k"}, clear=True):
        with pytest.raises(ValueError, match="LOSANT_APPLICATION_ID"):
            LosantClient()


def test_client_uses_default_base_url():
    with patch.dict(os.environ, {"LOSANT_API_KEY": "k", "LOSANT_APPLICATION_ID": "app-1"}, clear=True):
        client = LosantClient()
        assert "api.losant.com" in str(client._client.base_url)
        assert client.application_id == "app-1"


def test_losant_api_error_carries_status_code():
    err = LosantAPIError(status_code=403, message="forbidden")
    assert err.status_code == 403
    assert err.message == "forbidden"
