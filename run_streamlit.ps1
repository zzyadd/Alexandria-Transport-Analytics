# Streamlit on Windows rejects UNC/WSL network paths for multipage apps.
# Stage the project in a local Windows temp directory before starting it.
$projectRoot = $PSScriptRoot
$runtimeRoot = Join-Path $env:TEMP 'Alexandria-Transport-Analytics-runtime'

if (Test-Path $runtimeRoot) {
    Remove-Item -LiteralPath $runtimeRoot -Recurse -Force
}

New-Item -ItemType Directory -Path $runtimeRoot | Out-Null
Get-ChildItem -LiteralPath $projectRoot -Force |
    Where-Object { $_.Name -notin @('.git', '.agents', '.codex') } |
    Copy-Item -Destination $runtimeRoot -Recurse -Force
Set-Location -LiteralPath $runtimeRoot

python -m streamlit run (Join-Path $runtimeRoot 'app\Home.py') --server.headless true --server.port 8501
