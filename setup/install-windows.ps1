<#
    GEM toolchain installer (Windows)

    Installs everything needed to work on the GEM boards and run the
    simulations. Safe to re-run - it skips anything already present.

    Usage:
        powershell -ExecutionPolicy Bypass -File setup\install-windows.ps1
        powershell -ExecutionPolicy Bypass -File setup\install-windows.ps1 -SkipSim
#>
param(
    [switch]$SkipSim,       # skip Elmer + Gmsh
    [switch]$SkipMcp,       # skip cloning the MCP servers
    [switch]$DryRun         # print what would happen, change nothing
)

$ErrorActionPreference = "Stop"
function Say($m) { Write-Host "  $m" }
function Head($m) { Write-Host "`n=== $m ===" -ForegroundColor Cyan }
function Have($c) { $null -ne (Get-Command $c -ErrorAction SilentlyContinue) }

function Need($id, $name, $probe) {
    if ($probe -and (Have $probe)) { Say "$name already installed - skipping"; return }
    if ($DryRun) { Say "WOULD install $name ($id)"; return }
    Say "installing $name ..."
    winget install --id $id -e --accept-source-agreements --accept-package-agreements --silent
}

Head "preflight"
if (-not (Have winget)) {
    Write-Host "winget is required. Install 'App Installer' from the Microsoft Store." -ForegroundColor Red
    exit 1
}
Say "winget present"

Head "core toolchain"
Need "KiCad.KiCad"        "KiCad 10"      "kicad-cli"
Need "Python.Python.3.12" "Python 3.12"   "python"
Need "OpenJS.NodeJS.LTS"  "Node.js LTS"   "node"
Need "Git.Git"            "Git"           "git"
Need "GitHub.cli"         "GitHub CLI"    "gh"

Head "Java 25 (Freerouting needs exactly this)"
# The Freerouting jar is class-file v69. Java 21 will NOT run it, and
# check_freerouting reporting 'ready' on Java 21 is a FALSE POSITIVE.
$javaOk = $false
if (Have java) {
    $v = (& java -version 2>&1 | Select-Object -First 1) -replace '[^0-9.]',''
    if ($v -match '^(\d+)') { $javaOk = [int]$Matches[1] -ge 25 }
}
if ($javaOk) { Say "Java >= 25 present" } else { Need "Oracle.JDK.25" "JDK 25" $null }

Head "Python packages"
if (-not $DryRun) {
    python -m pip install --upgrade pip | Out-Null
    python -m pip install numpy scipy matplotlib pillow easyeda2kicad | Out-Null
}
Say "numpy scipy matplotlib pillow easyeda2kicad"

Head "paths"
foreach ($d in @("C:\KiCadProjects", "C:\Temp", "$HOME\.kicad-mcp")) {
    if (-not (Test-Path $d)) {
        if (-not $DryRun) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
        Say "created $d"
    } else { Say "$d exists" }
}
# C:\Temp must exist or Freerouting will not start at all.

Head "helper venvs (Python 3.13, separate from KiCad's 3.11)"
foreach ($v in @("gerber-venv", "kikit-venv")) {
    $p = "$HOME\.kicad-mcp\$v"
    if (Test-Path $p) { Say "$v exists"; continue }
    if ($DryRun) { Say "WOULD create $v"; continue }
    python -m venv $p
    & "$p\Scripts\python.exe" -m pip install --upgrade pip | Out-Null
    if ($v -eq "kikit-venv") { & "$p\Scripts\python.exe" -m pip install kikit | Out-Null }
    else { & "$p\Scripts\python.exe" -m pip install pcb-tools | Out-Null }
    Say "created $v"
}

if (-not $SkipSim) {
    Head "simulation tools"
    Say "Elmer FEM  -> https://www.elmerfem.org/blog/binaries/   (install manually)"
    Say "Gmsh       -> https://gmsh.info/                        (install manually)"
    Say "ngspice    -> already inside KiCad, nothing to do"
}

Head "Freerouting"
$fr = "$HOME\.kicad-mcp\freerouting.jar"
if (Test-Path $fr) { Say "freerouting.jar present" }
elseif ($DryRun) { Say "WOULD download freerouting.jar" }
else {
    try {
        $rel = Invoke-RestMethod "https://api.github.com/repos/freerouting/freerouting/releases/latest"
        $url = ($rel.assets | Where-Object { $_.name -like "*.jar" } | Select-Object -First 1).browser_download_url
        if ($url) { Invoke-WebRequest $url -OutFile $fr; Say "downloaded $(Split-Path $url -Leaf)" }
        else { Say "no .jar in the latest release - download manually" }
    } catch { Say "download failed: $_" }
}

if (-not $SkipMcp) {
    Head "MCP servers (pinned commits - the custom-tools patch needs them)"
    $root = "$HOME\kicad-mcp-servers"
    if (-not (Test-Path $root) -and -not $DryRun) { New-Item -ItemType Directory $root -Force | Out-Null }
    $patchDir = Join-Path $PSScriptRoot "kicad-mcp-patches"

    $servers = @(
        @{ dir="mixelpixx__KiCAD-MCP-Server";   url="https://github.com/mixelpixx/KiCAD-MCP-Server";     commit="d35dd01342c2ee6adbcd4522c60e0a8ac339f35f"; node=$true; patch=$true },
        @{ dir="MJP-Sys__kicad-mcp-server";     url="https://github.com/MJP-Sys/kicad-mcp-server";       commit="1647c28"; node=$true; patch=$false },
        @{ dir="Seeed-Studio__kicad-mcp-server";url="https://github.com/Seeed-Studio/kicad-mcp-server";  commit="1adf313"; node=$false; patch=$false }
    )

    foreach ($s in $servers) {
        $p = Join-Path $root $s.dir
        if (Test-Path $p) { Say "$($s.dir) already present - skipping" ; continue }
        if ($DryRun) { Say "WOULD clone $($s.dir) at $($s.commit)" ; continue }

        git clone $s.url $p
        Push-Location $p
        git checkout $s.commit 2>$null

        if ($s.patch) {
            $pf = Join-Path $patchDir "mixelpixx-custom-tools.patch"
            if (Test-Path $pf) {
                git apply --whitespace=nowarn $pf
                if ($LASTEXITCODE -eq 0) {
                    Say "applied the 23 custom tools (2032 lines)"
                } else {
                    Write-Host "  PATCH FAILED - trying a 3-way merge" -ForegroundColor Yellow
                    git apply -3 --whitespace=nowarn $pf
                    if ($LASTEXITCODE -ne 0) {
                        Write-Host "  STILL FAILED. get_unconnected_items, run_dfm, can_place_via" -ForegroundColor Red
                        Write-Host "  and 20 other tools will be MISSING. See docs/MCP-INSTALL-EXACT.md" -ForegroundColor Red
                    }
                }
            } else { Write-Host "  patch file not found at $pf" -ForegroundColor Red }
        }

        if ($s.node) {
            npm install
            npm run build 2>$null
            # this server imports its Python deps from its OWN python\ folder
            if (Test-Path "pythonequirements.txt") {
                python -m pip install --target python -r pythonequirements.txt | Out-Null
            }
            python -m pip install --target python pymupdf pynng kicad-python jsonschema `
                                                  pydantic requests python-dotenv protobuf sexpdata | Out-Null
            Say "vendored the Python deps into python\"
        } else {
            python -m venv .venv
            & ".venv\Scripts\python.exe" -m pip install -e . | Out-Null
        }
        Pop-Location
        Say "installed $($s.dir)"
    }

    Head "Autodesk Fusion - EXTENSION, not a config entry"
    Say "Claude Desktop -> Settings -> Extensions -> search 'Autodesk Fusion' -> install + enable"
    Say "then install Fusion 360 and LEAVE IT RUNNING before starting Claude"
    Say "a hand-written claude_desktop_config.json entry will NOT work - see docs/MCP-INSTALL-EXACT.md"
}

Head "MCP config"
$cfg = "$env:APPDATA\Claude\claude_desktop_config.json"
Say "template : setup\mcp-config.json"
Say "target   : $cfg"
Say "run      : python setup\fix-mcp-paths.py    (rewrites paths for your username)"

Head "done"
Say "next: python setup\verify-toolchain.py"
