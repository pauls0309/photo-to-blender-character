<# Sets a Windows PC up for this project. Safe to run again: it skips what is already there.
     powershell -ExecutionPolicy Bypass -File setup.ps1            install what is missing
     powershell -ExecutionPolicy Bypass -File setup.ps1 -Check     only report, change nothing
   Everything that is not a normal program goes in .\tools, so deleting that folder undoes it.
   -SkipMcp leaves out the optional MPFB MCP server.  -Blender <path> uses that blender.exe. #>
param([switch]$Check,[switch]$SkipMcp,[string]$Blender='C:\Program Files\Blender Foundation\Blender 5.0\blender.exe')
$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; Set-Location $PSScriptRoot; $T=Join-Path $PSScriptRoot 'tools'
$GnmCommit='69a73d4e70c0daacdb2af9e71cc8e52260868781'; $McpCommit='e0656e3727fef20c3204325972826d9d37427c19'
$Assets='https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip'
function Refresh-Path { $env:Path=[Environment]::GetEnvironmentVariable('Path','Machine')+';'+[Environment]::GetEnvironmentVariable('Path','User') }
function Test-Cmd($n) { [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function Invoke-Native { $c=$args[0]; $a=@($args|Select-Object -Skip 1); $p=$ErrorActionPreference; $ErrorActionPreference='Continue'; & $c @a | Out-Host; $r=$LASTEXITCODE; $ErrorActionPreference=$p; if ($r -ne 0) { throw "$c failed ($r)" } }
function Step($name,$ok,$do) {
  if (& $ok) { Write-Host "[ok]      $name" -ForegroundColor Green; return }
  if ($Check) { Write-Host "[missing] $name" -ForegroundColor Yellow; return }
  Write-Host "[install] $name" -ForegroundColor Cyan; & $do; Refresh-Path
  if (-not (& $ok)) { throw "$name is still missing after installing it. See SETUP.md." }
}
function Get-Py312 { if (Test-Cmd py) { $p=$ErrorActionPreference; $ErrorActionPreference='Continue'; $x=& py -3.12 -c 'import sys;print(sys.executable)' 2>$null; $ErrorActionPreference=$p; if ($x) { return $x } }; $q="$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"; if (Test-Path $q) { $q } }
function Get-UserExt { $b=$env:BLENDER_USER_RESOURCES; if (-not $b) { $b="$env:APPDATA\Blender Foundation\Blender\5.0" }; Join-Path $b 'extensions' }
function Get-Mpfb { foreach ($r in 'blender_org','user_default') { if (Test-Path (Join-Path (Get-UserExt) "$r\mpfb\blender_manifest.toml")) { return $r } } }
function Install-Winget { Invoke-Native winget install --exact --accept-source-agreements --accept-package-agreements --id @args }

Step 'Git (with Git Bash)' { Test-Cmd git } { Install-Winget Git.Git }
Step 'Python 3.12' { [bool](Get-Py312) } { Install-Winget Python.Python.3.12 }
Step 'Blender 5.0.1' { Test-Path $Blender } { Install-Winget BlenderFoundation.Blender --version 5.0.1 }
Step 'Claude Code' { Test-Cmd claude } { Install-Winget Anthropic.ClaudeCode }

Step 'Google GNM source' { Test-Path "$T\gnm\pyproject.toml" } { New-Item -ItemType Directory -Force $T | Out-Null; Invoke-Native git clone https://github.com/google/gnm.git "$T\gnm"; Invoke-Native git -C "$T\gnm" checkout --quiet $GnmCommit }
Step 'GNM Python environment (several GB)' { Test-Path "$T\venv\ready.txt" } {
  Invoke-Native (Get-Py312) -m venv "$T\venv"; $py="$T\venv\Scripts\python.exe"
  Invoke-Native $py -m pip install --quiet --upgrade pip; Invoke-Native $py -m pip install --quiet -e "$T\gnm[all]"; Invoke-Native $py -m pip install --quiet -r requirements.txt
  Invoke-Native $py -c 'import cv2,numba,scipy,PIL; from gnm.shape import gnm_numpy'; Set-Content "$T\venv\ready.txt" 'ok' }

Step 'MPFB 2 in Blender' { [bool](Get-Mpfb) } { Invoke-Native $Blender --online-mode --command extension install --sync --enable mpfb }
Step 'MakeHuman system assets (CC0, 281 MB, slow server: up to 40 minutes)' { $r=Get-Mpfb; $r -and (Test-Path (Join-Path (Get-UserExt) ".user\$r\mpfb\data\skins\young_caucasian_female\young_lightskinned_female_diffuse.png")) } {
  New-Item -ItemType Directory -Force $T | Out-Null; $z="$T\makehuman_system_assets_cc0.zip"; if (-not (Test-Path $z)) { Invoke-Native curl.exe -fL -C - --retry 3 -o "$z.part" $Assets; Move-Item "$z.part" $z }
  $d=Join-Path (Get-UserExt) ".user\$(Get-Mpfb)\mpfb\data"; New-Item -ItemType Directory -Force $d | Out-Null; Expand-Archive $z $d -Force }

if (-not $SkipMcp) {
  Step 'mpfb-mcp source' { Test-Path "$T\mpfb-mcp\pyproject.toml" } { New-Item -ItemType Directory -Force $T | Out-Null; Invoke-Native git clone https://github.com/makehumancommunity/mpfb-mcp.git "$T\mpfb-mcp"; Invoke-Native git -C "$T\mpfb-mcp" checkout --quiet $McpCommit }
  Step 'mpfb-mcp server' { Test-Path "$T\mpfb-mcp\.venv\Scripts\mpfb-mcp.exe" } { Invoke-Native (Get-Py312) -m venv "$T\mpfb-mcp\.venv"; Invoke-Native "$T\mpfb-mcp\.venv\Scripts\python.exe" -m pip install --quiet -e "$T\mpfb-mcp" }
  Step 'MPFB Bridge in Blender' { Test-Path (Join-Path (Get-UserExt) 'user_default\mpfb_bridge\blender_manifest.toml') } {
    New-Item -ItemType Directory -Force "$T\dist" | Out-Null; Invoke-Native $Blender --command extension build --source-dir "$T\mpfb-mcp\bridge\mpfb_bridge" --output-dir "$T\dist"
    Invoke-Native $Blender --command extension install-file -r user_default -e (Get-ChildItem "$T\dist\mpfb_bridge-*.zip" | Select-Object -Last 1).FullName }
  Write-Host "`nTo give Claude Code the MCP tools, run this once (SETUP.md, step 4):`n  claude mcp add --scope user mpfb -- `"$T\mpfb-mcp\.venv\Scripts\mpfb-mcp.exe`""
}
Write-Host "`nDone. Test it in Git Bash, in this folder:  bash all.sh clothes"
