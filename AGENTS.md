# Agent Notes

## Scope

- This repo is a Home Assistant custom integration for HACS; integration code lives under `custom_components/mlx_het_turbo/`.
- `main` is released/stable; `develop` receives PRs. Release tags are cut from `main` and should match `manifest.json` version, e.g. `v0.1.0`.

## Verification

- There is no test suite or CI config in this repo yet.
- Run the only documented check after Python changes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile custom_components/mlx_het_turbo/*.py
```

## Runtime/API Facts

- The integration polls `GET /api/hardware` on the mlx-het-turbo server every 10 seconds. The endpoint does not require authentication.
- `mlx-het-turbo-api-hardware.json` in the repo root is the reference response shape. Keep compatibility notes tied to that shape unless verified against another version.
- Do not log, document, or commit local logs with secrets or user network details.

## Entity Model

- Global sensors are defined in `SENSORS` in `sensor.py`; boolean flags are in `BINARY_SENSORS` in `binary_sensor.py`.
- There is a single device per configured server. There are no per-model dynamic entities; the active model is exposed as a text sensor.
- Keep raw mlx-het-turbo payload fields as attributes only on high-value sensors (`server_state`, `chip`, `progress`, `execution_mode`, and the ANE fraction sensors) to avoid bloating every entity.

## HACS/Public Repo

- Keep `hacs.json`, `manifest.json`, and README sensor lists in sync when adding/removing entities.
- `manifest.json` has no external `requirements`; prefer Home Assistant-provided libraries unless a dependency is truly necessary.
- Public-facing config strings in `strings.json` are English; add translation files instead of switching the base strings to another language.

## Contribution Workflow

- Follow `CONTRIBUTING.md`: branch from `develop`, open PRs into `develop`, merge/release to `main` separately.
- `.github/CODEOWNERS` assigns all files to `@osviel91`; avoid changing ownership without explicit request.
