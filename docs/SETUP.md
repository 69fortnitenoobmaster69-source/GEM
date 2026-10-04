# Toolchain — what to install, and why each piece is needed

`setup/install-windows.ps1` does all of this automatically. This page explains
what it installs and records the version traps that have already bitten.

---

## Required

| tool | version | why | download |
|---|---|---|---|
| **KiCad** | **10.0** | the boards are `(version 20260206)`; older KiCad will not open them | <https://www.kicad.org/download/> |
| **Python** | 3.11+ | every solver and verifier script | <https://www.python.org/downloads/> |
| **Node.js** | 20 LTS | the KiCad MCP servers are Node | <https://nodejs.org/en/download> |
| **Git** | any | this repo | <https://git-scm.com/download/win> |
| **GitHub CLI** | any | pushing | <https://cli.github.com/> |

Python packages: `numpy scipy matplotlib pillow`

---

## For the simulations

| tool | version | why | download |
|---|---|---|---|
| **Elmer FEM** | 9.0 or 26.1 | thermal on real copper geometry | <https://www.elmerfem.org/blog/binaries/> |
| **ngspice** | ships inside KiCad | power-path IR drop | already at `C:\Program Files\KiCad\10.0\bin\ngspice.dll` |
| **Gmsh** | 4.x | meshing for Elmer | <https://gmsh.info/> |

---

## For routing and parts

| tool | version | why | download |
|---|---|---|---|
| **Freerouting** | 1.9+ | autorouting — **never on the LED panel** | <https://github.com/freerouting/freerouting/releases> |
| **Java** | **25** | the Freerouting jar is class-file v69 | <https://jdk.java.net/25/> |
| **easyeda2kicad** | latest | vendor footprints and 3D models | `pip install easyeda2kicad` |

### Version traps that have already cost time

- **Freerouting needs Java 25.** `check_freerouting` reporting "ready" on Java 21
  is a **false positive** — it will fail at run time.
- Freerouting also needs `-Djdk.net.unixdomain.tmpdir=C:\Temp` to start at all.
  That is already in the MCP config.
- **The JLCPCB parts database**: the real 7.15 M-part file is
  `jlcpcb_parts_full.db`. The live `jlcpcb_parts.db` is a **50 KB stub** until
  you swap it, with every client closed.

---

## Paths that matter

| path | what |
|---|---|
| `C:\KiCadProjects\` | **all projects live here.** `create_project` fails on the spaced home path and on OneDrive Documents |
| `C:\Temp\` | must exist — Freerouting writes here |
| `~/.kicad-mcp/gerber-venv` | Python 3.13 venv for `import_gerber` |
| `~/.kicad-mcp/kikit-venv` | Python 3.13 venv for `panelize_board` |

Both venvs are separate from KiCad's own Python 3.11 and are created by the
install script.

### The spaced-username trap

The Windows user here is `Libano Perez Nicolas` — **with spaces**. That breaks
ESP-IDF firmware builds outright, and a directory junction does **not** fix it.
If you need to build the firmware, do it from a path with no spaces.

---

## Verify the install

```powershell
python  setup\verify-toolchain.py
```

It checks every tool, prints versions, and fails loudly on the Java-25 trap
rather than letting Freerouting pretend it is ready.
