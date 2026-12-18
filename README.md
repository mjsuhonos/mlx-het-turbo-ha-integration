# MLX HET Turbo for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)

Home Assistant custom integration for monitoring an [mlx-het-turbo](https://github.com/mjsuhonos/mlx-het-turbo) server on Apple Silicon.

It polls the `/api/hardware` endpoint and exposes hardware capability, calibration, execution policy, and generation status metrics as Home Assistant sensors.

## Features

- Local polling, no cloud dependency.
- UI setup through Home Assistant config flow, URL only — no API key required.
- HACS custom repository compatible.
- Chip capability and unified memory sensors.
- GPU/ANE performance and calibration sensors.
- Execution policy sensors with raw policy payloads as attributes.
- Live generation status: state, active model, progress, elapsed/warmup time.
- Binary sensors for ANE activity, cache readiness, and toolchain availability.

## Install

### HACS

1. Open **HACS > Integrations > Custom repositories**.
2. Add `https://github.com/mjsuhonos/mlx-het-turbo-ha-integration`.
3. Select category **Integration**.
4. Install **MLX HET Turbo**.
5. Restart Home Assistant.

### Manual

Copy `custom_components/mlx_het_turbo` into your Home Assistant `custom_components` folder and restart Home Assistant.

## Configure

Add the integration from **Settings > Devices & services > Add integration > MLX HET Turbo**.

Use the mlx-het-turbo server URL, for example `http://m6.local:8088` or `http://127.0.0.1:8088`.

The integration polls `GET /api/hardware` every 10 seconds. The endpoint does not require authentication.

## Sensors

| Sensor | Unit | Description |
| --- | --- | --- |
| Server state | text | Current server state (`ready`, running states, errors). Includes `detail`, `last_error`, `last_traceback`, `mcp_command`, and verified speedup as attributes. |
| Active model | text | Model currently loaded for generation. |
| Progress | % | Current generation progress. Includes `step`, `total`, and `stage` as attributes. |
| Elapsed time | s | Elapsed generation time, when running. |
| Warmup time | s | Model warmup duration. |
| Chip | text | Human-readable chip label. Includes device name, architecture, generation, tier, ANE format, and 512-enable flag as attributes. |
| Unified memory | GB | Total unified memory of the chip. |
| Recommended working set | GB | Recommended memory working set. |
| GPU BF16 performance | TFLOPS | Calibrated GPU BF16 throughput. |
| GPU Q8 performance | TFLOPS | Calibrated GPU Q8 throughput. |
| ANE QKV performance | TFLOPS | Calibrated ANE QKV throughput. |
| ANE FFN performance | TFLOPS | Calibrated ANE FFN throughput. |
| Dual ANE speedup | x | Measured dual-ANE speedup factor. |
| BF16/Q8 QKV/FFN ANE fraction | % | Fraction of each stage executed on the ANE. Video variants exposed as attributes. |
| Calibration duration | s | Time the calibration run took. |
| Calibrated at | timestamp | When calibration completed. |
| Execution mode | text | Active execution mode string. Includes tile size, ANE window, SRAM chunking, and stage constants as attributes. |
| Estimated ANE disk | GB | Estimated ANE-resident weights on disk. |
| Estimated GPU weights | GB | Estimated GPU-resident weights. |

## Binary Sensors

| Sensor | Description |
| --- | --- |
| ANE active | Whether the ANE is currently in use. |
| ANE cache ready | Whether the ANE cache is prepared. |
| Metal available | Metal toolchain availability. |
| Swift compiler available | `swiftc` availability. |
| Dual ANE recommended | Whether the calibration recommends dual-ANE execution. |
| GPU NAX support | Chip has GPU NAX units. |
| Dual ANE support | Chip has a dual-ANE configuration. |

## Security

The `/api/hardware` endpoint does not require authentication. Keep mlx-het-turbo on a trusted network, or put it behind HTTPS/authentication if you expose it outside localhost/LAN.

## Compatibility

Tested against the mlx-het-turbo `/api/hardware` response shape as of the `mlx-het-turbo-api-hardware.json` example in this repository. If the endpoint changes, open an issue with the response shape and Home Assistant logs.

## Development

Run a quick syntax check before pushing changes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile custom_components/mlx_het_turbo/*.py
```
