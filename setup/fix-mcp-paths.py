"""Rewrite <HOME> in mcp-config.json for this machine and install it."""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, "mcp-config.json")
home = os.path.expanduser("~")
dst = os.path.join(os.environ.get("APPDATA", ""), "Claude", "claude_desktop_config.json")

raw = open(src, encoding="utf8").read().replace("<HOME>", home.replace("\\", "\\\\"))
cfg = json.loads(raw)

print("home   :", home)
print("target :", dst)
missing = []
for name, s in cfg["mcpServers"].items():
    exe = s["command"]
    ok = os.path.exists(exe) or shutil.which(exe)
    arg0 = s["args"][0] if s.get("args") else ""
    argok = (not arg0.startswith(home)) or os.path.exists(arg0)
    print("  %-18s %s%s" % (name, "OK" if ok else "MISSING COMMAND",
                            "" if argok else "  (entry script not found)"))
    if not ok or not argok:
        missing.append(name)

if "--write" not in sys.argv:
    print("\ndry run. re-run with --write to install.")
    sys.exit(0)

os.makedirs(os.path.dirname(dst), exist_ok=True)
if os.path.exists(dst):
    shutil.copy2(dst, dst + ".bak")
    print("backed up existing config -> claude_desktop_config.json.bak")
open(dst, "w", encoding="utf8").write(json.dumps(cfg, indent=2))
print("installed. restart Claude Desktop.")
if missing:
    print("\nthese servers will NOT start until installed:", ", ".join(missing))
