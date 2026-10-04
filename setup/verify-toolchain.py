"""Check the toolchain is really installed and really usable.

Fails loudly on the traps that have already cost time on this project, rather
than letting a tool report 'ready' when it is not.
"""
import os
import re
import shutil
import subprocess
import sys

OK, BAD, WARN = "  OK  ", " FAIL ", " WARN "
problems = []


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=False)
        return (r.stdout + r.stderr).strip()
    except Exception as e:
        return "ERROR: %s" % e


def check(label, ok, detail="", fatal=True):
    print("[%s] %-24s %s" % (OK if ok else (BAD if fatal else WARN), label, detail))
    if not ok and fatal:
        problems.append(label)


print("=" * 66)
print("GEM toolchain check")
print("=" * 66)

# --- core ---
kc = shutil.which("kicad-cli") or r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
v = run([kc, "--version"]) if os.path.exists(kc) or shutil.which("kicad-cli") else ""
check("KiCad CLI", v.startswith("10."), v.splitlines()[0] if v else "not found")

for name, cmd, pat in (("Python", [sys.executable, "--version"], r"3\.(1[1-9]|[2-9]\d)"),
                       ("Node.js", ["node", "--version"], r"v(2[0-9]|[3-9]\d)"),
                       ("Git", ["git", "--version"], r"\d"),
                       ("GitHub CLI", ["gh", "--version"], r"\d")):
    exe = cmd[0]
    if exe != sys.executable and not shutil.which(exe):
        check(name, False, "not found")
        continue
    out = run(cmd)
    check(name, bool(re.search(pat, out)), out.splitlines()[0] if out else "")

# --- the Java 25 trap ---
if shutil.which("java"):
    out = run(["java", "-version"])
    m = re.search(r'"(\d+)', out)
    major = int(m.group(1)) if m else 0
    check("Java >= 25", major >= 25,
          "found %s  <-- Freerouting needs 25; 'ready' on 21 is a FALSE POSITIVE"
          % (major or "?"))
else:
    check("Java >= 25", False, "not found")

# --- python packages ---
for p in ("numpy", "scipy", "matplotlib", "PIL"):
    try:
        __import__(p)
        check("py:" + p, True)
    except ImportError:
        check("py:" + p, False, "pip install " + ("pillow" if p == "PIL" else p))

# --- paths ---
for d, why in ((r"C:\KiCadProjects", "projects must live here (spaced home path breaks create_project)"),
               (r"C:\Temp", "Freerouting will not start without it")):
    check("path " + d, os.path.isdir(d), why)

home = os.path.expanduser("~")
for v_ in ("gerber-venv", "kikit-venv"):
    p = os.path.join(home, ".kicad-mcp", v_)
    check("venv " + v_, os.path.isdir(p), p, fatal=False)

# --- simulation ---
elmer = [d for d in (r"C:\Program Files\Elmer 26.1-Release",
                     r"C:\Program Files\Elmer 9.0-Release") if os.path.isdir(d)]
check("Elmer FEM", bool(elmer), elmer[0] if elmer else
      "https://www.elmerfem.org/blog/binaries/", fatal=False)
ng = r"C:\Program Files\KiCad\10.0\bin\ngspice.dll"
check("ngspice (in KiCad)", os.path.exists(ng), ng, fatal=False)
check("Gmsh", bool(shutil.which("gmsh")), "https://gmsh.info/", fatal=False)

# --- MCP servers ---
root = os.path.join(home, "kicad-mcp-servers")
for s in ("mixelpixx__KiCAD-MCP-Server", "MJP-Sys__kicad-mcp-server",
          "Seeed-Studio__kicad-mcp-server"):
    check("mcp " + s.split("__")[0], os.path.isdir(os.path.join(root, s)), fatal=False)

cfg = os.path.join(os.environ.get("APPDATA", ""), "Claude", "claude_desktop_config.json")
check("Claude MCP config", os.path.exists(cfg),
      cfg if os.path.exists(cfg) else "run setup/fix-mcp-paths.py --write", fatal=False)

# --- gh auth, needed to push ---
if shutil.which("gh"):
    out = run(["gh", "auth", "status"])
    check("GitHub login", "Logged in" in out or "logged in to" in out,
          "run: gh auth login", fatal=False)

print("=" * 66)
if problems:
    print("MISSING (required): " + ", ".join(problems))
    print("run setup/install-windows.ps1")
    sys.exit(1)
print("all required tools present")
