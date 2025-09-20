# Changelog
All notable changes will be documented here.

## [1.0.0] - 2025-09-20
- Scaffolded reef-doser-plus repo (docs, templates, structure)


# Changelog

All notable changes to this project will be documented here.  
This project follows [Semantic Versioning](https://semver.org/).

---

## [2.0.0] – 2025-09-20
### Added
- Modular file layout (`main.py`, `config.py`, `wifi_time.py`, `pumps.py`, `scheduler.py`, `web.py`, `utils.py`).
- `.gitignore` to exclude `secrets.py` and `doser_cfg.json`.
- `README.md` with clear setup steps, file layout, and `secrets.py` template.
- VS Code tasks (`tasks.json`) for build & sync (safe/full).

### Changed
- Refactored **all logic out of a monolithic `main.py`** into dedicated modules.
- More robust config persistence (temp file rename before overwrite).
- Safe sync workflows skip secrets and runtime config.
- Startup now prints clear Wi-Fi/IP and web UI access hints.

### Removed
- Future plan for 3rd/4th pump (kept project strictly 2-pump for this line).

---

## [1.0.0] – 2025-09-20
### Added
- Baseline **reef-doser-2pump** firmware.
- Single `main.py` monolithic implementation.
- Features:
  - Wi-Fi with multiple SSIDs from `secrets.py`.
  - RTC with NTP sync + TZ offset.
  - Manual and auto split dosing.
  - Calibration (ml/min per pump).
  - Web UI with schedules, calibration, and quick controls.
  - Non-blocking pump runs (web UI remains responsive).
  - Config persistence in `doser_cfg.json`.
