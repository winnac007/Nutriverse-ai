$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Invoke-Checked {
    param([string]$Command, [string[]]$Arguments)
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Command failed with exit code $LASTEXITCODE" }
}
Invoke-Checked node @('-e', 'console.log(process.version, process.platform, process.arch); if(process.platform !== "win32" || !["x64","arm64"].includes(process.arch)) throw Error("Use native 64-bit Windows Node.js")')
foreach ($folder in @('node_modules', '.next')) {
    if (Test-Path -LiteralPath $folder) { Remove-Item -LiteralPath $folder -Recurse -Force }
}
Invoke-Checked npm.cmd @('ci', '--include=optional')
Invoke-Checked node @('-e', 'const p="@next/swc-win32-"+process.arch+"-msvc"; try { require(p); console.log("Native SWC loaded:",p) } catch(e) { console.error(e); console.error("Check the matching Microsoft Visual C++ Redistributable and Windows security settings."); process.exit(1) }')
Write-Host 'SWC native compiler loaded. Run npm run dev or npm run build.'
