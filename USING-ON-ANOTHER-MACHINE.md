# Using this on another machine

Start to finish. Assumes a clean Windows PC with nothing installed.

---

## Step 1 — get the repo

Install Git and the GitHub CLI first (<https://git-scm.com/> ·
<https://cli.github.com/>), then:

```bash
gh auth login --hostname github.com --git-protocol https --web
gh repo clone 69fortnitenoobmaster69-source/GEM
cd GEM
```

> At **"Where do you use GitHub?"** choose **GitHub.com**.
> Choosing **Other** asks for an enterprise *server hostname*; typing a username
> there gives `error connecting to <name>`.

No GitHub account? Download the ZIP from the repo page instead — but then you
cannot push changes back, and this repo is how the project moves between
machines.

---

## Step 2 — install the toolchain

```powershell
powershell -ExecutionPolicy Bypass -File setup\install-windows.ps1
```

Installs KiCad 10, Python, Node, Git, gh, **JDK 25**, the Python packages,
Freerouting, clones and builds the three KiCad MCP servers, and creates
`C:\KiCadProjects`, `C:\Temp` and both helper venvs.

Add `-DryRun` to see what it would do without changing anything.

### Four things it cannot install

| | why | link |
|---|---|---|
| **Elmer FEM** | no winget package | <https://www.elmerfem.org/blog/binaries/> |
| **Gmsh** | no winget package | <https://gmsh.info/> |
| **Autodesk Fusion** | account-linked installer | <https://www.autodesk.com/products/fusion-360> |
| **Roblox Studio** *(other project)* | account-linked | <https://create.roblox.com/> |

---

## Step 3 — wire up the MCP servers

```bash
python setup\fix-mcp-paths.py            # dry run - checks every path
python setup\fix-mcp-paths.py --write    # backs up, then installs
```

Rewrites the config for your username and drops it at
`%APPDATA%\Claude\claude_desktop_config.json`. **Restart Claude Desktop.**

---

## Step 4 — prove it works

```bash
python setup\verify-toolchain.py
```

Checks every tool and **fails loudly on the Java trap** — Freerouting's
`check_freerouting` reporting "ready" on Java 21 is a false positive.

Then confirm the MCP servers are actually live by asking Claude for something
only they can do:

> "run get_board_info on panel-v6-work/LEDsFlexV6.kicad_pcb"

**A server that is listed but not responding looks exactly like a working one
until you call it.**

---

## Step 5 — brief the assistant

Open Claude in this folder and say:

> **read docs/START-HERE.md**

That gives it the read order, the five notes to read before touching anything,
how you work, and what is still open.

---

## Where things are

| | |
|---|---|
| the seven shipping files | `deliverables/` — **source of truth**, update in place |
| the in-progress panel fix | `panel-v6-work/` — **not shipped** |
| the engineering record | `deliverables/00-SYSTEM-CHECK.md` |
| the PCB process + all 129 checks | `docs/CLAUDE.md` |
| which MCP tool for which job | `docs/KICAD_AI_GUIDE.md` |
| Elmer and ngspice method | `docs/SIMULATION.md` |
| the verification plan | `docs/VERIFICATION.md` |
| **every program, MCP and connector** | **`docs/TOOLS.md`** |
| **exact MCP clone/patch/build steps** | **`docs/MCP-INSTALL-EXACT.md`** |
| 94 traps already hit | `docs/memory/` |

---

## Working projects live outside this repo

KiCad projects must sit in **`C:\KiCadProjects\`** — `create_project` fails on a
home path containing spaces and on OneDrive Documents. To continue the panel
work:

```bash
mkdir C:\KiCadProjects\LEDsFlexV6_SHARED
copy panel-v6-work\* C:\KiCadProjects\LEDsFlexV6_SHARED\
xcopy /E /I panel-v6-work\LEDsFlexV4.pretty C:\KiCadProjects\LEDsFlexV6_SHARED\LEDsFlexV4.pretty
```

**Copy the whole folder, not just the `.kicad_pcb`.** Missing `.kicad_dru` gives
499 phantom DRC violations; missing `fp-lib-table` / `sym-lib-table` gives 5476
phantom ERC warnings. Both happened on this project.

---

## Pushing work back

```bash
git add -A
git commit -m "what changed"
git push
```

Keep `deliverables/` as the seven files, updated in place — same names, same
formats, no `-v2`.

---

## Two things that will not travel

**Your modified KiCad MCP server.** The installer clones upstream, which does
**not** include the custom tools this project relies on. Push your local
`mixelpixx__KiCAD-MCP-Server` as its own repo and point the installer at your
fork. See `docs/TOOLS.md`.

**OAuth connectors.** GitHub, Figma, Gmail, Semrush, Notion, Slack and the rest
must be signed in on each machine. No script can do it for you.
