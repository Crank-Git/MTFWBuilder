"""The fixed home form works with htmx, native form submission and the build queue."""

import json
import sys

import pytest
from playwright.sync_api import expect

from mtfwbuilder.database import record_firmware_source
from mtfwbuilder.services.presets import MESH_MAZOWSZE, mesh_mazowsze
from mtfwbuilder.services.registry_generator import registry_entries
from tests.conftest import FIRMWARE_VERSION
from tests.e2e.conftest import PROJECT_CONFIG, _free_port, _serve, _server_env

pytestmark = pytest.mark.e2e


@pytest.fixture(scope="module")
def preset_server(tmp_path_factory):
    base = tmp_path_factory.mktemp("mesh-mazowsze")
    env = _server_env(base, config_form_mode=MESH_MAZOWSZE)
    source = base / "firmware" / FIRMWARE_VERSION
    source.mkdir(parents=True)
    # A synthetic scan supports this preset. Other tests exercise incompatible scans.
    keys = set(mesh_mazowsze({})) | {"USERPREFS_CONFIG_OWNER_SHORT_NAME", "USERPREFS_CONFIG_OWNER_LONG_NAME"}
    (source / ".userprefs-keys.json").write_text(json.dumps({"keys": sorted(keys), "enum_values": None}))
    record_firmware_source(
        base / "mtfwbuilder.db",
        {
            "version": FIRMWARE_VERSION,
            "channel": "stable",
            "path": str(source),
            "installed_at": "2026-12-01T00:00:00+00:00",
            "size_bytes": 0,
            "status": "ready",
        },
        registry_entries(json.loads(PROJECT_CONFIG.read_text())),
    )
    port = _free_port()
    command = [sys.executable, "-m", "uvicorn", "mtfwbuilder.main:app", "--host", "0.0.0.0", "--port", str(port)]
    with _serve(command, env, port) as url:
        yield url


def test_preview_download_and_fake_build(page, preset_server):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(preset_server)
    page.locator('[name="owner_short_name"]').fill("WAW")
    page.locator('[name="owner_long_name"]').fill("Mesh Warszawa")
    assert page.locator('#configForm input:not([type="hidden"])').count() == 2
    page.locator("#previewBtn").click()
    expect(page.locator("#preview-container")).to_contain_text("USERPREFS_MQTT_ADDRESS")
    expect(page.locator("#preview-container")).to_contain_text("loranet.pl")
    with page.expect_download() as download:
        page.locator("#downloadBtn").click()
    output = json.loads(download.value.path().read_text())
    assert output == mesh_mazowsze({"owner_short_name": "WAW", "owner_long_name": "Mesh Warszawa"})
    page.locator('#device-results [data-env="heltec-v4"]').click()
    page.locator("#buildBtn").click()
    expect(page.locator("#build-panel")).to_contain_text("Download", timeout=30000)
    assert errors == []


def test_native_download_without_javascript(browser, preset_server):
    context = browser.new_context(java_script_enabled=False, accept_downloads=True)
    try:
        page = context.new_page()
        page.goto(preset_server)
        page.locator('[name="owner_short_name"]').fill("WAW")
        with page.expect_download() as download:
            page.locator("#downloadBtn").click()
        assert json.loads(download.value.path().read_text()) == mesh_mazowsze({"owner_short_name": "WAW"})
    finally:
        context.close()
