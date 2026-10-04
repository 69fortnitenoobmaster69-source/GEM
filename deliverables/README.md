# deliverables — the seven shipping files

**These are the source of truth.** Open these before any project folder; the
working trees under `C:\KiCadProjects` can be stale forks.

| file | what |
|---|---|
| `00-SYSTEM-CHECK.md` | the engineering record - every "why is it like this" is answered here |
| `GEM-FAB-latest.zip` | gerbers, drill, BOM, CPL, schematic PDF for all three boards |
| `GEM-FIRMWARE-latest.zip` | ESP32-S3 firmware + flash tooling |
| `GEM-APP-latest.zip` | the companion app |
| `GEM-STEP-latest.zip` | 3D models, all three boards |
| `GEM_Cases.zip` | printable enclosures |
| `png/` | board renders, top and bottom |

## Rules

- **Update in place.** Overwrite the file, keep the same name and format. Never
  create a `-v2`.
- The panel gerbers declare **0.12 mm polyimide, 0.5 oz, ENIG**. 0.11 mm forces
  1/3 oz copper on JLCPCB's form, which is why it is 0.12.
- BOM/CPL designators are **comma-separated, never hyphen ranges** - JLCPCB's
  importer does not expand them and the order goes on engineering hold.
- The CPL is **hand-corrected**. A plain `export_pos` destroys that alignment.
