# Exact install — MCP servers, verified against the original machine

Every path, URL, commit and build step below was read off the working install,
not guessed.

---

# 1. Autodesk Fusion — it is an EXTENSION, not a config entry

**This is why editing `claude_desktop_config.json` never worked for Fusion.**
It is installed as a Claude Desktop Extension:

```
ID        ant.dir.gh.autodesk.fusion-mcp
Name      Autodesk Fusion            Version  1.0.1
Author    Autodesk, Inc.
Runtime   node, entry_point index.js
Config    { "command": "node", "args": ["${__dirname}/index.js"],
            "env": { "PORT": "${user_config.port}" } }
Installed %APPDATA%\Claude\Claude Extensions\ant.dir.gh.autodesk.fusion-mcp
Settings  %APPDATA%\Claude\Claude Extensions Settings\ant.dir.gh.autodesk.fusion-mcp.json
          -> { "isEnabled": true }
```

## Install it

1. Open **Claude Desktop → Settings → Extensions** (or the connectors directory)
2. Search **Autodesk Fusion**, install, ensure it is **Enabled**
3. Install Fusion 360 itself — <https://www.autodesk.com/products/fusion-360>
4. **Start Fusion and leave it running.** The extension talks to a live Fusion
   session over a local port. No Fusion running = no tools, and the failure looks
   exactly like the extension being missing.

Do **not** hand-write a Fusion entry into `claude_desktop_config.json`. The
extension manages its own port through `user_config.port`; a hand-written entry
will not get one.

Log, if it misbehaves:
`%APPDATA%\Claude\logs\mcp-server-Autodesk Fusion.log`

---

# 2. The three KiCad MCP servers

All three live under `%USERPROFILE%\kicad-mcp-servers\`.

| folder | upstream | pinned commit | state |
|---|---|---|---|
| `mixelpixx__KiCAD-MCP-Server` | <https://github.com/mixelpixx/KiCAD-MCP-Server> | `d35dd01` (2026-08-09) | **MODIFIED — 2032 lines** |
| `MJP-Sys__kicad-mcp-server` | <https://github.com/MJP-Sys/kicad-mcp-server> | `1647c28` (2026-03-22) | stock source |
| `Seeed-Studio__kicad-mcp-server` | <https://github.com/Seeed-Studio/kicad-mcp-server> | `1adf313` (2026-08-07) | stock, clean |

---

## 2a. mixelpixx — the PRIMARY server

> **Use the fork. It already contains the 23 tools — there is no patch to apply
> and nothing to lose on an upstream pull.**
>
> ```powershell
> git clone https://github.com/69fortnitenoobmaster69-source/kicad-mcp-gem mixelpixx__KiCAD-MCP-Server
> cd mixelpixx__KiCAD-MCP-Server
> npm install ; npm run build
> python -m pip install --target python -r pythonequirements.txt
> python -m pip install --target python pymupdf pynng kicad-python kicad-skip `
>         jsonschema pydantic requests python-dotenv protobuf sexpdata typing-extensions
> ```
>
> The patch below is the fallback, kept in case the fork is ever unavailable.


**13 tracked files changed, +2032 / −142 lines**, adding **23 tools** that
upstream does not have:

```
get_board_3d_view   highlight_net        check_route_path    can_place_via
get_free_space      get_unconnected_items  get_trace_length  match_lengths
chain_components    add_test_points      run_dfm             audit_decoupling
calc_trace_width    calc_impedance       set_stackup         suggest_placement
place_component_array  autoplace_silkscreen  delete_zone     remove_layer
estimate_cost       import_gerber        panelize_board      diff_boards
```

`get_unconnected_items` is the **true completeness oracle** used throughout this
project; `get_board_2d_view`'s region crop is how every board image was made.
Losing these loses the method.

The diff is saved as **`setup/kicad-mcp-patches/mixelpixx-custom-tools.patch`**.

### Install, exactly

```powershell
mkdir "$env:USERPROFILE\kicad-mcp-servers"
cd    "$env:USERPROFILE\kicad-mcp-servers"

git clone https://github.com/mixelpixx/KiCAD-MCP-Server mixelpixx__KiCAD-MCP-Server
cd mixelpixx__KiCAD-MCP-Server

# pin to the commit the patch was made against - it will not apply to HEAD
git checkout d35dd01342c2ee6adbcd4522c60e0a8ac339f35f

# restore the 23 custom tools
git apply --whitespace=nowarn `
  "<repo>\setup\kicad-mcp-patches\mixelpixx-custom-tools.patch"

# build the Node side
npm install
npm run build          # produces dist\index.js, which the MCP config points at

# the Python side: deps are VENDORED into python\, not installed system-wide
python -m pip install --target python -r python\requirements.txt
python -m pip install --target python pymupdf pynng kicad-python jsonschema `
                                      pydantic requests python-dotenv protobuf sexpdata
```

**Why `--target python`:** this server imports its Python dependencies from its
own `python\` folder, not from your system interpreter. Installing them normally
leaves the server unable to find them.

### Verify the patch took

```powershell
git diff --stat          # expect: 13 files changed, 2032 insertions(+), 142 deletions(-)
```

Then ask Claude for a tool only the patch provides:

> "run get_unconnected_items on panel-v6-work/LEDsFlexV6.kicad_pcb"

If that tool does not exist, the patch did not apply.

### If the patch will not apply

Upstream has moved. Either stay on the pinned commit, or 3-way merge:

```powershell
git apply -3 --whitespace=nowarn "<repo>\setup\kicad-mcp-patches\mixelpixx-custom-tools.patch"
```

**Better long-term fix:** push your modified server as its own private repo and
clone that instead. Then there is no patch to apply and nothing to lose on an
upstream pull.

```powershell
cd "$env:USERPROFILE\kicad-mcp-servers\mixelpixx__KiCAD-MCP-Server"
git add -A ; git commit -m "local custom tools"
gh repo create kicad-mcp-custom --private --source=. --remote=fork --push
```

---

## 2b. MJP-Sys — stock source, vendored deps only

**No source modifications.** The 71 untracked files are all vendored Python
packages under `python\`.

```powershell
cd "$env:USERPROFILE\kicad-mcp-servers"
git clone https://github.com/MJP-Sys/kicad-mcp-server MJP-Sys__kicad-mcp-server
cd MJP-Sys__kicad-mcp-server
git checkout 1647c28
npm install ; npm run build
python -m pip install --target python -r python\requirements.txt
```

## 2c. Seeed-Studio — Python, uses a venv

Completely clean, no modifications.

```powershell
cd "$env:USERPROFILE\kicad-mcp-servers"
git clone https://github.com/Seeed-Studio/kicad-mcp-server Seeed-Studio__kicad-mcp-server
cd Seeed-Studio__kicad-mcp-server
git checkout 1adf313
python -m venv .venv
.venv\Scripts\python -m pip install -e .
```

Its config entry points at `.venv\Scripts\python.exe` with
`PYTHONPATH=<folder>\src`.

---

# 3. Roblox Studio *(other project)*

Registered in **Claude Code's** `~/.claude.json`, not the desktop config, and the
two differ:

```
desktop : cmd.exe /c call %USERPROFILE%\.mcp-launchers\roblox-studio.bat
code    : cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat
```

The launcher ships with Roblox Studio. Nothing to build.

---

# 4. Two config files, not one

| file | used by | holds |
|---|---|---|
| `%APPDATA%\Claude\claude_desktop_config.json` | Claude Desktop | kicad ×3, blender, windows-mcp, Roblox |
| `%USERPROFILE%\.claude.json` | Claude Code | the same servers, plus a per-project section |
| `%APPDATA%\Claude\Claude Extensions\` | Claude Desktop | **Autodesk Fusion** |

Editing only one leaves the other stale — that is exactly how Fusion came to be
missing from this repo's first version.

---

# 5. Order that works

1. KiCad 10, Node 20, Python 3.11+
2. The three KiCad servers — clone, pin, **apply the patch to mixelpixx**, build
3. `python setup\fix-mcp-paths.py --write`
4. Install the Fusion extension in Claude Desktop, start Fusion
5. Restart Claude Desktop
6. `python setup\verify-toolchain.py`
7. Prove it: ask for `get_unconnected_items` (patch) and a Fusion read (extension)
