# Architecture diagrams

Every diagram on the site is drawn in [draw.io](https://www.drawio.com/) with the AWS Architecture Icons,
the Kubernetes icon set and open-source brand logos (Simple Icons, CC0). Each diagram has an editable
`.drawio` file and an `.svg` export with a fixed light theme (white background, `color-scheme: light`),
so it stays readable on dark pages.

| Files | Used on |
|---|---|
| `independent-0X-*` | `independent-projects/0X-*.html` (also copied as SVG and PNG to `independent-projects/downloads/architecture/`) |
| `project-0X-*` | `project-pocs/0X-*.html`, `case-studies/README.md`, the Word downloads |
| `farmer-buddy-architecture` | `personal-projects/farmer-buddy/` |
| `platform-work-*` | `platform-work/` |
| `platform-golden-path`, `sre-reliability-loop`, `aiops-assisted-operations` | `golden-path/`, `sre/`, `aiops/` |

## Changing a diagram

The `.drawio` files are generated. Change the layout in `tools/diagrams/gen_drawio.py`, then:

```powershell
python -I tools/diagrams/gen_drawio.py
python -I tools/diagrams/export.py            # all diagrams, needs draw.io desktop
python -I tools/diagrams/export.py project-02 # only matching names
```

`export.py` replaces draw.io's `light-dark()` colours with the light value and warns when a diagram is wider than 1200px.
If you edit a `.drawio` file by hand in draw.io instead, export it as SVG with the same file name and run `export.py` on it.
