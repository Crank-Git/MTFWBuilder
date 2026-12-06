"""The home form's fixed Mesh Mazowsze factory defaults and shared generation paths."""

import json
from html.parser import HTMLParser
from unittest.mock import AsyncMock

import pytest
from fastapi.exceptions import RequestValidationError
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from mtfwbuilder.config import Settings
from mtfwbuilder.models import ConfigRequest
from mtfwbuilder.routers.config_generator import generate_for_version
from mtfwbuilder.services.build_service import BuildContext
from mtfwbuilder.services.jsonc_generator import generate_jsonc
from mtfwbuilder.services.presets import MESH_MAZOWSZE, mesh_mazowsze
from mtfwbuilder.services.userprefs_keys import KeyScan
from mtfwbuilder.time_zones import to_posix_tz
from tests.conftest import fixture_variant

PRESET = {"preset": MESH_MAZOWSZE}


@pytest.fixture
async def client(app):
    app.state.settings.config_form_mode = "mesh-mazowsze"
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client


def test_preset_contains_only_the_requested_defaults():
    output = json.loads(generate_jsonc(PRESET))
    assert len(output) == 36
    assert output["USERPREFS_TZ_STRING"] == to_posix_tz("Europe/Warsaw")
    assert output["USERPREFS_FIRMWARE_EDITION"] == "meshtastic_FirmwareEdition_DIY_EDITION"
    assert output["USERPREFS_CHANNELS_TO_WRITE"] == "3"
    for slot, (name, psk) in enumerate((("MediumFast", "01"), ("WAWtest", "41"), ("PLwaw", "00"))):
        assert output[f"USERPREFS_CHANNEL_{slot}_NAME"] == name
        assert output[f"USERPREFS_CHANNEL_{slot}_PSK"] == f"{{ 0x{psk} }}"
        assert output[f"USERPREFS_CHANNEL_{slot}_UPLINK_ENABLED"] == "true"
        assert output[f"USERPREFS_CHANNEL_{slot}_DOWNLINK_ENABLED"] == "false"
    assert output["USERPREFS_CHANNEL_0_PRECISION"] == "17"
    assert "USERPREFS_CHANNEL_1_PRECISION" not in output
    assert "USERPREFS_CHANNEL_2_PRECISION" not in output
    assert output["USERPREFS_CONFIG_LORA_REGION"].endswith("_EU_868")
    assert output["USERPREFS_LORACONFIG_MODEM_PRESET"].endswith("_MEDIUM_FAST")
    assert output["USERPREFS_CONFIG_DEVICE_ROLE"].endswith("_CLIENT_MUTE")
    for key in (
        "USERPREFS_CONFIG_LORA_IGNORE_MQTT",
        "USERPREFS_CONFIG_LORA_CONFIG_OK_TO_MQTT",
        "USERPREFS_CONFIG_SMART_POSITION_ENABLED",
        "USERPREFS_MQTT_ENABLED",
        "USERPREFS_MQTT_ENCRYPTION_ENABLED",
    ):
        assert output[key] == "true"
    assert output["USERPREFS_CONFIG_POSITION_BROADCAST_INTERVAL"] == "10800"
    assert output["USERPREFS_CONFIG_DEVICE_TELEM_UPDATE_INTERVAL"] == "14400"
    assert output["USERPREFS_MQTT_ADDRESS"] == "loranet.pl"
    assert output["USERPREFS_MQTT_ROOT_TOPIC"] == "msh/PL/MZ/Warszawa"
    for key in ("USERPREFS_MQTT_USERNAME", "USERPREFS_MQTT_PASSWORD", "USERPREFS_RINGTONE_RTTTL"):
        assert output[key] == ""
    assert output["USERPREFS_OEM_TEXT"] == "Mesh Mazowsze"
    assert output["USERPREFS_OEM_FONT_SIZE"] == "0"
    assert output["USERPREFS_OEM_IMAGE_WIDTH"] == "50"
    assert output["USERPREFS_OEM_IMAGE_HEIGHT"] == "28"
    assert output["USERPREFS_OEM_IMAGE_DATA"].count("0x") == 196
    assert "USERPREFS_CONFIG_LORA_OK_TO_MQTT" not in output


def test_only_names_can_override_the_preset_and_other_settings_remain_default():
    request = ConfigRequest.model_validate(
        {
            **PRESET,
            "owner_short_name": "WAW",
            "owner_long_name": "Warszawa",
            "mqtt_address": "elsewhere",
            "channels_to_write": "8",
            "button_pin": "12",
            "channel_0[psk]": "invalid",
            "wifi_enabled": "true",
            "tz_string": "invalid",
        }
    )
    output = json.loads(generate_jsonc(request.generator_input()))
    assert output == {
        **mesh_mazowsze({}),
        "USERPREFS_CONFIG_OWNER_SHORT_NAME": "WAW",
        "USERPREFS_CONFIG_OWNER_LONG_NAME": "Warszawa",
    }
    assert mesh_mazowsze({}) == json.loads(generate_jsonc(PRESET))


@pytest.mark.parametrize("names", [{}, {"owner_short_name": "", "owner_long_name": ""}])
def test_absent_or_empty_names_use_firmware_defaults(names):
    request = ConfigRequest.model_validate({**PRESET, **names})
    output = json.loads(generate_jsonc(request.generator_input()))
    assert "USERPREFS_CONFIG_OWNER_SHORT_NAME" not in output
    assert "USERPREFS_CONFIG_OWNER_LONG_NAME" not in output


@pytest.mark.parametrize(
    "names",
    [
        {"owner_short_name": "12345"},
        {"owner_long_name": "ą" * 13},
        {"owner_short_name": "a//b"},
        {"owner_long_name": "a//b"},
    ],
)
def test_invalid_names_are_rejected(names):
    with pytest.raises(ValidationError):
        ConfigRequest.model_validate({**PRESET, **names})


def test_preset_never_silently_drops_unsupported_keys():
    request = ConfigRequest.model_validate(PRESET)
    keys = frozenset(mesh_mazowsze({}))
    scan = KeyScan("supported", keys, None)
    assert json.loads(generate_for_version(request, scan)) == mesh_mazowsze({})
    missing = "USERPREFS_CONFIG_LORA_CONFIG_OK_TO_MQTT"
    with pytest.raises(RequestValidationError, match=missing):
        generate_for_version(request, KeyScan("old", keys - {missing}, None))


async def test_preview_download_and_generate_use_the_same_preset(client):
    body = {**PRESET, "owner_short_name": "WAW", "owner_long_name": "Mesh Warszawa"}
    generate = await client.post("/api/v1/generate", json=body)
    preview = await client.post("/api/v1/preview", data=body)
    download = await client.post("/api/v1/download", data=body)
    assert generate.status_code == preview.status_code == download.status_code == 200
    assert generate.json()["content"] == preview.json()["content"] == download.text
    output = json.loads(download.text)
    assert output == mesh_mazowsze(body)
    assert "compatibility has not been verified" in download.headers["X-Userprefs-Note"]


async def test_form_build_submits_the_identical_preset(client, app, monkeypatch):
    body = {**PRESET, "owner_short_name": "WAW", "owner_long_name": "Mesh Warszawa"}
    ctx = BuildContext("preset-test", fixture_variant("heltec-v4"), "{}", app.state.settings)
    submit = AsyncMock(return_value=ctx)
    monkeypatch.setattr(app.state.build_queue, "submit", submit)
    response = await client.post(
        "/api/v1/build-firmware",
        data={
            "owner_short_name": body["owner_short_name"],
            "owner_long_name": body["owner_long_name"],
            "variant": "heltec-v4",
            "config_source": "form",
            "mqtt_address": "ignored",
            "channels_to_write": "8",
        },
    )
    assert response.status_code == 202
    assert json.loads(submit.call_args.args[1]) == mesh_mazowsze(body)


async def test_preset_version_error_is_visible_in_preview_and_build(client, monkeypatch):
    scan = KeyScan("incompatible", frozenset(), None)
    for module in ("config_generator", "firmware_builder"):
        monkeypatch.setattr(f"mtfwbuilder.routers.{module}.key_scan", AsyncMock(return_value=scan))
    response = await client.post("/api/v1/preview", data=PRESET, headers={"HX-Request": "true"})
    assert response.status_code == 422
    assert "does not read USERPREFS_FIRMWARE_EDITION" in response.text
    response = await client.post(
        "/api/v1/build-firmware",
        data={
            **PRESET,
            "variant": "heltec-v4",
            "config_source": "form",
        },
    )
    assert response.status_code == 422


class _Fields(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_form = False
        self.fields = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form" and attrs.get("id") == "configForm":
            self.in_form = True
        if self.in_form and tag in ("input", "select", "textarea"):
            self.fields.append(attrs)

    def handle_endtag(self, tag):
        if tag == "form":
            self.in_form = False


async def test_home_form_offers_only_two_optional_names_and_a_hidden_preset(client):
    response = await client.get("/")
    assert response.status_code == 200
    parser = _Fields()
    parser.feed(response.text)
    editable = [field for field in parser.fields if field.get("type") != "hidden"]
    assert {field["name"] for field in editable} == {"owner_short_name", "owner_long_name"}
    assert all("required" not in field for field in editable)
    assert {"type": "hidden", "name": "preset", "value": MESH_MAZOWSZE} in parser.fields
    assert 'id="buildBtn"' in response.text
    assert 'id="firmware_version"' in response.text
    for removed in ("channel-import", "profileSelect", "saveProfileBtn", "configTabList", "js/profiles.js"):
        assert removed not in response.text


def test_mesh_mazowsze_is_the_application_default():
    assert Settings().config_form_mode == MESH_MAZOWSZE


@pytest.mark.parametrize("route", ["generate", "preview", "download"])
async def test_server_preset_applies_even_without_the_hidden_field(client, route):
    response = await client.post(f"/api/v1/{route}", json={"owner_short_name": "WAW", "mqtt_address": "ignored"})
    assert response.status_code == 200
    content = response.text if route == "download" else response.json()["content"]
    assert json.loads(content) == mesh_mazowsze({"owner_short_name": "WAW"})


@pytest.mark.parametrize("route", ["generate", "preview", "download"])
async def test_name_errors_are_422_without_the_hidden_field(client, route):
    response = await client.post(f"/api/v1/{route}", json={"owner_short_name": "12345"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "owner_short_name"]
