# Project Overview

`miroms` (`tw_version` branch) hosts the full-catalog Xiaomi ROM data repository (HyperOS and MIUI across `api/v1/`, `api/v2/`, `api/v3/`) together with the static Taiwan ROM Update Tracker (`tw.html`).

# Key Paths

- `api/v3/devices/<device>.json`: Source of truth for V3 device data (HyperOS + MIUI, structured `tags`, multi-brand arrays, and chronological `roms` lists).
- `images/<codename>.png`: Official device artwork referenced by `tw.html`.
- `generate_tw_focus.py`: Standalone Python stdlib static site generator that reads `api/v3/devices/*.json` and `images/` to produce `tw.html`. Never edit `tw.html` or `assets/css/tw.css` directly.
- `assets/css/input.css`, `tailwind.config.js`, `package.json`: Tailwind CSS v3 build pipeline outputting minified `assets/css/tw.css`.
- `.github/workflows/sync.yml`: Syncs upstream `HegeKen/miroms` (`master`) into `tw_version`.
- `.github/workflows/update-tw-page.yml`: Strips upstream `CNAME` if reintroduced, builds `assets/css/tw.css`, regenerates `tw.html`, and commits changes on `tw_version`.

# Building and Running

- Install Node dependencies locally: `npm install --ignore-scripts`
- Build CSS: `npm run build:css`
- Generate `tw.html`: `uv run generate_tw_focus.py`

# Development Conventions

- **V3 Branch Matching**: Identify Taiwan Stable via `tags.branch == "CNTP"` and Global Stable via `tags.branch == "GBOO"`.
- **Cross-Generation Version Comparison**: HyperOS (`OS*`) always ranks above MIUI (`V*` and legacy MIUI builds) before comparing numeric version tuples.
- **System Filter & URL Params**: `tw.html` defaults to `HyperOS` and supports switching between `HyperOS`, `全部（HyperOS + MIUI）`, and `MIUI`, synchronized with `?sys=`, `?q=`, `?brand=`, and `?days=`.
- **Browser Support & Modern Web Guidance**: Always consult `Modern Web Guidance` before editing HTML, CSS, or client-side JavaScript. Prefer Baseline native web platform features with progressive enhancement or lightweight fallbacks where needed.
