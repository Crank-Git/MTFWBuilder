<h1 align="center">MTFWBuilder</h1>

<p align="center"><b>Meshtastic UF2/Bin firmware builder and userPrefs.jsonc configuration GUI.</b> Self-hosted, with flashing and push config in the browser.</p>

<p align="center">
  <a href="https://github.com/Crank-Git/MTFWBuilder/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Crank-Git/MTFWBuilder/ci.yml?branch=dev&style=flat-square&label=ci&labelColor=343a40"></a>
  <img alt="Python version" src="https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2FCrank-Git%2FMTFWBuilder%2Fmain%2Fpyproject.toml&style=flat-square&label=python&labelColor=343a40&color=4caf50">
  <a href="LICENSE"><img alt="License: GPL-3.0-or-later" src="https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2FCrank-Git%2FMTFWBuilder%2Fmain%2Fpyproject.toml&query=%24.project.license&label=license&style=flat-square&labelColor=343a40&color=4caf50"></a>
</p>

<p align="center">
  <a href="#install"><b>Install</b></a> ·
  <a href="#quick-start"><b>Quick start</b></a> ·
  <a href="#documentation"><b>Docs</b></a> ·
  <a href="docs/deploy.md"><b>Deploy</b></a>
</p>

<p align="center">
  <img src="docs/images/builder.png" alt="The MTFWBuilder build page: the Device tab of the config form with an owner name filled in, and the Build Firmware section with the Heltec V4 variant selected on firmware v2.7.26." width="720">
</p>

## Mesh Mazowsze — predefiniowany formularz

Domyślnie strona `/` pozwala wpisać tylko opcjonalne `short_name` (4 znaki) i
`long_name` (25 bajtów UTF-8). Pozostawienie pola pustego zachowuje nazwę domyślną firmware.
Wybór wariantu urządzenia i wersji firmware pozostaje dostępny do kompilacji.

Stałe ustawienia są w [`mtfwbuilder/data/mesh_mazowsze.json`](mtfwbuilder/data/mesh_mazowsze.json).
Podgląd, pobieranie i kompilacja z formularza korzystają z tego samego pliku po stronie serwera.
Puste dane logowania MQTT i pusty dzwonek są zapisywane jawnie; niewymienione klucze nie są
zapisywane, więc pozostają domyślne firmware. Logo OEM jest zapisane bez zmian.
Adres brokera to `loranet.pl`, strefa Warszawy ma format POSIX, a zgoda MQTT używa klucza
`USERPREFS_CONFIG_LORA_CONFIG_OK_TO_MQTT`.

Jeżeli skan wybranej wersji firmware wykryje nieobsługiwany klucz, aplikacja zwróci błąd 422,
zamiast pominąć ustawienie profilu. Bez skanu można pobrać pełny plik, ale jego zgodność nie
jest potwierdzona (ostrzeżenie w podglądzie i nagłówku `X-Userprefs-Note`).

Dotychczasowy pełny formularz opisany poniżej jest zachowany jako opcjonalny tryb zgodności:
`config_form_mode: full` w `config.yaml` lub `MTFW_CONFIG_FORM_MODE=full`.
Bez tego ustawienia aktywny jest tryb `mesh-mazowsze`; nie trzeba zmieniać konfiguracji wdrożenia.
Tryb ten upraszcza formularz, nie jest blokadą pozostałych funkcji API, profili, flot ani Push config.

## Why MTFWBuilder

I made MTFWBuilder because it's easy to have a GUI to build and flash these firmwares when
you need to flash a bunch of devices quickly.

You fill in the config form, and MTFWBuilder writes `userPrefs.jsonc` and compiles the
firmware with PlatformIO. Your settings become factory defaults: the device applies them on
first boot and on factory reset. From there you flash the build from the same page, and push
anything a userPrefs key can't hold to a running device.

- **Builds.** ESP32 variants give an app `.bin` and a `.factory.bin`. nRF52840, RP2040 and
  RP2350 variants give a `.uf2`.
- **Device list per firmware version.** It comes from `pio project config --json-output` on
  the installed firmware source, so it follows upstream with no list kept in this repo.
- **Browser flashing.** ESP32-family builds flash over Web Serial with esptool-js. Full
  install erases the device and writes the factory image at `0x0`. Update writes the app
  partition only. UF2 builds get the download and the bootloader steps.
- **Push config.** Connect over Web Serial or Web Bluetooth, see a diff of the device against
  a profile, pick the sections, and push. Router roles and the module settings go this way.
- **Module settings.** The Modules tab holds serial, store and forward, range test, external
  notification, neighbor info, detection sensor and paxcounter. They're saved in profiles
  and sent by push config, never compiled in.
- **Profiles and fleets.** Save the form as a profile. A fleet run makes one build per
  device in a fleet, and Download all gives one zip with a `manifest.csv`.
- **Channel share.** Import a channel URL or a `meshtastic --export-config` YAML, and export
  the channels as a URL and a QR code.

## Requirements

- **Docker** with Compose, or **[uv](https://docs.astral.sh/uv/)**. uv installs Python 3.13
  from `.python-version`; Python 3.14 is supported too.
- **Internet access from the server** when an admin installs a firmware version. The install
  downloads the firmware source from GitHub and the PlatformIO packages and toolchains.
- **A Chromium-based browser** for flashing and push config: Chrome or Edge on a desktop for
  Web Serial, or Chrome on Android for Web Bluetooth. The page must be on `localhost` or
  HTTPS. Building and downloading don't need either API.

## Install

### Docker

```bash
git clone https://github.com/Crank-Git/MTFWBuilder.git
cd MTFWBuilder
docker compose up -d
```

This builds the image and serves the app on port 5000. State lives in two volumes: `data`
(firmware sources, artifacts, the database and `config.yaml`) and `platformio` (PlatformIO
packages and toolchains).

### Manual

```bash
git clone https://github.com/Crank-Git/MTFWBuilder.git
cd MTFWBuilder
uv sync --no-dev
uv run uvicorn mtfwbuilder.main:app --host 0.0.0.0 --port 5000
```

`--host 0.0.0.0` listens on every interface. Use `--host 127.0.0.1` to keep it on this
machine.

## Quick start

1. **Get the admin password.** There's no default. On first start the app generates a
   random password and logs it once, as `Generated admin password: ...`. Read it with
   `docker compose logs mtfwbuilder`, or from the terminal for a manual install. Only its
   hash is saved, so it never shows again. To choose your own, copy `config.yaml.example`,
   set `admin_password`, and restart:

   ```bash
   # Manual install
   mkdir -p data && cp config.yaml.example data/config.yaml   # edit admin_password

   # Docker
   cp config.yaml.example config.yaml                          # edit admin_password
   docker compose exec -T mtfwbuilder tee /data/config.yaml < config.yaml > /dev/null
   docker compose restart mtfwbuilder
   ```

   At startup the app hashes the password with bcrypt and removes the plaintext from the
   file. It also generates `secret_key` if you leave it at the example value.
2. **Install a firmware version.** Open `http://localhost:5000/admin`, sign in, and click
   **Install stable** (or **Install alpha**, or an exact tag). The install downloads the
   firmware source, runs `pio pkg install` for its platforms and toolchains, and reads the
   device list. The first install takes a while, which is normal: the limit is one hour.
3. **Build.** Open `http://localhost:5000/`, fill in the config tabs, search for your
   variant, pick the firmware version, and click **Build**. Progress streams live, and the
   artifacts are listed when the build completes.
4. **Flash in the browser.** For an ESP32-family build, choose **Full install** or
   **Update** and click **Flash**. Update keeps the device's saved settings, so your factory
   defaults don't apply. For a UF2 build, download the `.uf2` and follow the bootloader
   steps on the page.
5. **Push config.** Open `/push-config`, choose a profile, connect via USB or Bluetooth,
   review the diff, select the sections, and click **Push**. The device restarts after the
   commit.

<p align="center">
  <img src="docs/images/build-flash.png" alt="A completed build of the Heltec V4 variant: the progress steps, the artifact table with factory, app, manifest and littlefs files, and the Flash from the browser panel with Full install selected." width="720">
</p>

## Configuration

All state lives in the data directory: firmware sources, artifacts, the database and
`config.yaml`. `MTFW_DATA_DIR` sets it. The default is `data/` in the project root, and
`/data` in Docker.

`config.yaml` takes the settings in `config.yaml.example` (`admin_password`, `secret_key`,
build settings, logging). Each setting can also come from an `MTFW_<FIELD>` environment
variable, and [docs/external.md](docs/external.md) lists them. If `secret_key` changes, the
secrets stored in profiles don't decrypt anymore and must be entered again.

## How it works

| Part | Technology |
|---|---|
| Backend | FastAPI and uvicorn, one process |
| Pages | Jinja2 templates, htmx 2.0 and Bootstrap 5.3, vendored in `static/vendor/`, no JavaScript build step |
| Build progress | Server-Sent Events through the htmx SSE extension |
| Device registry | `pio project config --json-output` per firmware version, stored in SQLite ([ADR 0006](docs/adr/0006-registry-from-pio-config.md)) |
| Database | SQLite through aiosqlite: builds, firmware sources, the registry, profiles and fleets |
| Builds | PlatformIO, one compile per build ([ADR 0005](docs/adr/0005-compile-per-build.md)) |
| Flashing | esptool-js 0.7.1 over Web Serial |
| Push config | `@meshtastic/core` 2.6.7 with the Web Serial and Web Bluetooth transports ([ADR 0008](docs/adr/0008-meshtastic-js-library.md)) |
| Auth | bcrypt password hash and signed cookie sessions, CSRF token on every admin change |

## Documentation

| Page | Covers |
|---|---|
| [docs/api.md](docs/api.md) | Every `/api/v1` route. The running app also serves OpenAPI at `/docs`. |
| [docs/deploy.md](docs/deploy.md) | Docker production with nginx and HTTPS, upgrades, volumes, troubleshooting |
| [docs/external.md](docs/external.md) | `MTFW_*` environment variables and upstream services |
| [docs/adr/](docs/adr/) | Architecture decision records |
| [docs/specs/spec.md](docs/specs/spec.md) | The project spec and its feature pages |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Project structure, tests, pull requests |

## Development

```bash
uv sync                                          # with the dev group
uv run python -m playwright install chromium     # browser for the E2E tests in tests/e2e/
uv run pytest                                    # tests, with a fake pio on PATH
uv run ruff check mtfwbuilder/ tests/            # lint
uv run ruff format mtfwbuilder/ tests/           # format
uv run uvicorn mtfwbuilder.main:app --reload --port 5000
```

Branch from `dev` and open the pull request to `dev`. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

- **No default admin password.** With no `admin_password` in `config.yaml` (and no
  `MTFW_ADMIN_PASSWORD_HASH`), the first start generates a random password, saves only its
  bcrypt hash, and logs the password once. Read it from that first log, or set your own.
- **The app listens on every interface.** The manual command above uses `--host 0.0.0.0`,
  and Docker publishes port 5000 on every host interface. Put it behind the nginx overlay
  ([docs/deploy.md](docs/deploy.md)) before you expose it.
- Admin passwords are stored as bcrypt hashes. Session cookies are HttpOnly and
  SameSite=Lax. They're Secure when the request is `https`, or when a proxy listed in
  `MTFW_TRUSTED_PROXIES` sends `X-Forwarded-Proto: https`. The app ignores that header
  from any other address, so plain `http://localhost` sign-in still works.
- When a build ends, the project scrubs the firmware source: it deletes `userPrefs.jsonc`,
  `.pio/build_cache` and the `.pio/build/<env>/` directory of the build. A failed or
  cancelled build also scrubs. A config that holds a secret is never cached.
- Each build gets its own build directory. The periodic cleanup deletes one older than
  `build_max_age_seconds`.
- Subprocess calls take argument lists, never `shell=True`.
- The app sends a strict Content-Security-Policy (scripts only from the server, plus a
  per-request nonce for the push config import map), `X-Frame-Options: DENY`, `nosniff`,
  `Referrer-Policy: same-origin`, and a Permissions-Policy that turns off camera, mic, USB
  and the rest and keeps Web Serial on this origin. Web Bluetooth isn't listed, because
  Linux Chromium flags it as unknown; its browser default is already this origin only.
  nginx adds HSTS. If your `nginx/nginx.conf` came from an older example,
  remove its `X-Frame-Options`, `X-Content-Type-Options` and `Referrer-Policy` lines.
- Rate limits on sign-in and builds: `10/minute` (`MTFW_LOGIN_RATE_LIMIT`) and `5/minute`
  (`MTFW_BUILD_RATE_LIMIT`). Behind a proxy, set `MTFW_TRUSTED_PROXIES` so the limiter
  reads `X-Forwarded-For` from it.
- Uploads are capped at 64 KB. The artifact download serves only the names in the build's
  artifact list.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

Built with FastAPI, htmx, Bootstrap, PlatformIO, esptool-js and `@meshtastic/core`.

---

<sub>Part of <a href="https://github.com/Crank-Git#off-grid-and-everything-else"><b>Off-grid and everything else</b></a>.
Siblings: <a href="https://github.com/Crank-Git/ATAK-Map-Downloader">ATAK-Map-Downloader</a> ·
<a href="https://github.com/Crank-Git/issue-flow-codex">issue-flow-codex</a> ·
<a href="https://github.com/Crank-Git/simpletetris">simpletetris</a> ·
<a href="https://github.com/Crank-Git/simplebubblebobble">simplebubblebobble</a> ·
Built by <a href="https://github.com/Crank-Git">Crank</a></sub>
