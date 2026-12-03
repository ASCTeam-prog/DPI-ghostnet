# ASC GhostNet DPI

![Version](https://img.shields.io/badge/version-1.0.0-00F0FF?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![UI](https://img.shields.io/badge/UI-Flet%20Glassmorphism-00FF66?style=for-the-badge)

> **[Русская версия документации (README.ru.md)](README.ru.md)**

**ASC GhostNet DPI** is a Windows network utility and interactive CLI-style desktop tool built with **Flet**. It combines kernel-level TCP packet fragmentation via **WinDivert**, **Xray-core** tunnel process management, Windows Registry proxy & DNS control, CPU affinity isolation, and built-in network diagnostics/benchmarking inside a single dark glassmorphism terminal interface.

---

## Table of Contents

- [Features](#features)
- [Architecture & Project Structure](#architecture--project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration (`ghostnet_config.json`)](#configuration-ghostnet_configjson)
- [Usage & CLI Commands](#usage--cli-commands)
- [Important Notes & Limitations](#important-notes--limitations)
- [Disclaimer](#disclaimer)

---

## Features

- **Kernel-Level DPI Bypass (`WinDivert`)**: Intercepts outbound TCP traffic on ports `80` and `443` with non-empty payloads, splits packets at a configurable byte offset (`fragment_size`), and recalculates TCP sequence numbers (`seq_num`) on the fly.
- **Xray Tunnel Controller**: Generates an Xray SOCKS5 + VLESS Reality JSON configuration and manages `bin/xray.exe` as a hidden background process (`CREATE_NO_WINDOW`).
- **Windows System Proxy & DNS Control**:
  - Toggles system-wide proxy settings in the Windows Registry (`HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings`).
  - Applies static primary DNS (`1.1.1.1`) via `netsh`.
- **Panic Protocol (`AntiBanSystem`)**: One-command network stack reset (`ipconfig /flushdns`, `ipconfig /release`, `ipconfig /renew`).
- **CPU Core Isolation (`CpuOptimizer`)**: Pins the application process to the last logical CPU core via `psutil` process affinity.
- **Async HTTP Benchmark (`NetworkStresser`)**: Runs concurrent `aiohttp` request bursts and reports total duration, RPS, HTTP `200` successes, and failures.
- **Built-in Network Diagnostics**: `ping`, `nslookup`, `netstat`, `ipconfig`, `route`, `speed`, and `sysinfo` directly inside the app terminal.
- **Cyber-Terminal UI**: Glassmorphism dark theme (`#0A0E17`), auto-scrolling timestamped log buffer, high-contrast neon mode (`contrast`), and simulated packet flow monitor (`matrix`).

---

## Architecture & Project Structure

```text
DPI-ghostnet/
├── main.py                     # Application entry point (Flet async app & CPU isolation)
├── requirements.txt            # Python dependencies
├── ghostnet_config.json        # Auto-generated Pydantic configuration file
├── bin/                        # External binaries directory (manual setup)
│   ├── xray.exe                # Xray-core executable (not included in pip packages)
│   └── config.json             # Generated Xray Reality configuration
├── core/                       # Backend engine package ("GhostNet Engine Core")
│   ├── __init__.py
│   ├── anti_ban.py             # DNS cache flush & DHCP release/renew panic protocol
│   ├── config_manager.py       # Pydantic v2 config schema & JSON loader/saver
│   ├── cpu_optimizer.py        # CPU affinity pinning to the last logical core
│   ├── net_manager.py          # Windows Registry proxy & netsh DNS management
│   ├── packet_modifier.py      # WinDivert (pydivert) TCP payload fragmentation loop
│   ├── stress_tests.py         # Asynchronous aiohttp RPS benchmarking tool
│   └── xray_controller.py      # Xray-core config generator & subprocess controller
└── gui/                        # Frontend package ("GhostNet Front Face")
    ├── __init__.py
    ├── theme.py                # Colors, Consolas typography, and Glassmorphism styles
    ├── log_panels.py           # Auto-scrolling ListView log widget with ring buffer
    ├── matrix_effect.py        # Standalone MatrixStreamer background traffic simulator
    └── terminal_page.py        # Main CLI component, ASCII banner, and command parser
```

---

## Requirements

- **OS**: Windows 10 / Windows 11 (required for `winreg`, `pydivert`/WinDivert driver, `netsh`, `ipconfig`, `route`, `findstr`).
- **Python**: `3.10+` (uses PEP 585 type annotations and modern `asyncio`).
- **Privileges**: **Administrator privileges** are required for WinDivert packet interception (`dpi on`), changing DNS via `netsh` (`dns set`), and DHCP renewal (`panic`).
- **Python Dependencies** (`requirements.txt`):

```txt
flet>=0.23.0,<0.27.0
pydantic>=2.0.0
psutil>=5.9.0
pydivert>=2.1.0
aiohttp>=3.9.0
```

> **Note on versions:**
> - `flet>=0.23.0,<0.27.0` is required because the UI uses `page.window.*` and synchronous `page.update()` (Flet `0.23+`) alongside `ft.colors` / `ft.app()` (deprecated/removed in newer Flet releases).
> - `pydantic>=2.0.0` is required because `ConfigManager` uses `.model_dump()`.

---

## Installation

1. **Clone the repository:**

```bash
git clone https://github.com/ASCTeam-prog/DPI-ghostnet.git
cd DPI-ghostnet
```

2. **Create and activate a virtual environment (recommended):**

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. **Install Python dependencies:**

```bash
pip install -r requirements.txt
```

4. *(Optional)* **Add Xray-core binary for `xray` commands:**
   - Create a `bin/` directory in the project root if it does not exist.
   - Download `xray.exe` from the official Xray-core releases and place it at `bin/xray.exe`.

5. **Run the application (as Administrator for full functionality):**

```bash
python main.py
```

---

## Configuration (`ghostnet_config.json`)

On the first launch, `ConfigManager` validates and creates `ghostnet_config.json` in the project root using Pydantic:

```json
{
    "fragment_size": 2,
    "sni_strategy": "fake_letter",
    "dns_primary": "1.1.1.1",
    "dns_secondary": "8.8.8.8",
    "proxy_port": 10808,
    "matrix_speed": 0.2
}
```

| Parameter | Type | Default | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `fragment_size` | `int` | `2` | `1..15` | TCP payload split size in bytes used by `PacketModifier` |
| `sni_strategy` | `str` | `"fake_letter"` | — | SNI strategy label (`fake_letter`, `split`, `hex_mod`) |
| `dns_primary` | `str` | `"1.1.1.1"` | — | Primary secure DNS address displayed/used in config |
| `dns_secondary` | `str` | `"8.8.8.8"` | — | Secondary DNS address stored in config |
| `proxy_port` | `int` | `10808` | `1024..65535` | Local SOCKS proxy port for Xray & Windows system proxy |
| `matrix_speed` | `float` | `0.2` | `0.05..2.0` | Matrix animation speed value stored in config |

---

## Usage & CLI Commands

Type commands into the bottom input bar of the terminal window and press `Enter`:

### Core Engines & System Control

| Command | Arguments | Description |
| :--- | :--- | :--- |
| `help` | — | Display the list of available commands |
| `status` | — | Re-check CPU core isolation and show `DPI` & `XRAY` engine states |
| `config` | — | Print `fragment_size`, `proxy_port`, and `dns_primary` from `ghostnet_config.json` |
| `dpi` | `on` / `off` | Start or stop WinDivert TCP packet fragmentation (`ports 80/443`) |
| `xray` | `on` / `off` | Generate `bin/config.json` and launch or terminate `bin/xray.exe` |
| `proxy` | `on` / `off` | Enable or disable the Windows Registry system proxy (`127.0.0.1:<proxy_port>`) |
| `dns` | `set` / `chk` | `set`: switch `"Ethernet"` adapter DNS to `1.1.1.1`; `chk`: print configured primary DNS |
| `panic` | — | Flush DNS cache and run `ipconfig /release` + `ipconfig /renew` |

### Network Diagnostics & Benchmarking

| Command | Arguments | Description |
| :--- | :--- | :--- |
| `sysinfo` | — | Show OS, version, CPU architecture, processor info, and hostname |
| `ping` | `[host]` | Send 2 ICMP echo requests to `[host]` (e.g., `ping 1.1.1.1`) |
| `nslookup` | `[host]` | Resolve domain name to IPv4 via `socket.gethostbyname` (e.g., `nslookup github.com`) |
| `netstat` | — | Display up to 10 active `ESTABLISHED` TCP connections |
| `ipconfig` | — | Show local IPv4, Subnet, and Default Gateway lines from `ipconfig` |
| `route` | — | Filter Windows routing table (`route print`) for `0.0.0.0` routes |
| `speed` | — | Measure HTTP response latency to `https://www.google.com` |
| `stress` | `[url]` | Run an async `aiohttp` RPS benchmark (40 requests, concurrency 8) |

### Interface & Visuals

| Command | Arguments | Description |
| :--- | :--- | :--- |
| `contrast` | — | Toggle high-contrast neon log prefixes (`💚`, `🚨`, `💛`, `⚡`) |
| `matrix` | — | Start or stop the simulated live network packet hex-dump stream |
| `clear` | — | Clear terminal output while preserving the ASC ASCII banner |

---

## Important Notes & Limitations

- **Xray Reality Template**: `XrayController.generate_reality_config()` currently generates a demonstration/mock VLESS Reality template (`server.asc-team.xyz`, placeholder UUID) inside `bin/config.json`. Replace the outbound settings in `core/xray_controller.py` (or edit `bin/config.json` and adjust startup flow) to connect to a real Xray server.
- **Network Interface Name**: `dns set` targets the Windows interface named `"Ethernet"` by default (`NetworkManager.set_secure_dns`). If your active adapter is named `"Wi-Fi"` or something else (e.g., localized Windows names), update the interface name in `gui/terminal_page.py` / `core/net_manager.py`.
- **`ipconfig` Output Filter**: The `ipconfig` command filters output using `findstr /R "IPv4-адрес Основной Subnet"`, which is tailored primarily to Russian-localized Windows `ipconfig` output (plus `"Subnet"`).
- **Packet Simulation**: Both `matrix` (`TerminalPage._matrix_loop`) and `gui/matrix_effect.py` generate **simulated** traffic logs for visual demonstration, not live sniffed packets.

---

## Disclaimer

This software is provided for educational, research, and personal network diagnostics purposes. Always ensure you have authorization before running network stress tests (`stress`) against any remote target.
