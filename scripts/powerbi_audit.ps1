param(
    [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
    [string]$Output = 'POWERBI_AUDIT.md'
)

$ErrorActionPreference = 'Stop'
$powerbi = Join-Path $Root 'powerbi'
$report = Join-Path $powerbi 'Alexandria_transportation.Report'
$model = Join-Path $powerbi 'Alexandria_transportation.SemanticModel'
$pages = Join-Path $report 'definition/pages'

$jsonFiles = Get-ChildItem $powerbi -Recurse -File -Filter '*.json'
$invalidJson = @()
foreach ($file in $jsonFiles) {
    try { Get-Content $file.FullName -Raw | ConvertFrom-Json | Out-Null }
    catch { $invalidJson += $file.FullName }
}

$pageFiles = Get-ChildItem $pages -Recurse -File -Filter 'page.json'
$visualFiles = Get-ChildItem $pages -Recurse -File -Filter 'visual.json'
$pageRows = foreach ($page in $pageFiles) {
    $definition = Get-Content $page.FullName -Raw | ConvertFrom-Json
    $pageVisuals = $visualFiles | Where-Object { $_.FullName.StartsWith($page.DirectoryName) }
    $types = foreach ($visual in $pageVisuals) {
        try { (Get-Content $visual.FullName -Raw | ConvertFrom-Json).visual.visualType } catch { 'invalid' }
    }
    "| $($definition.displayName) | $($pageVisuals.Count) | $((($types | Group-Object | ForEach-Object { "$($_.Name): $($_.Count)" }) -join ', ')) |"
}

$tmdlFiles = Get-ChildItem $model -Recurse -File -Filter '*.tmdl'
$relationshipFile = Join-Path $model 'definition/relationships.tmdl'
$relationshipLines = if (Test-Path $relationshipFile) {
    (Get-Content $relationshipFile | Where-Object { $_ -match '^relationship ' }).Count
} else { 0 }
$measureCount = (Get-ChildItem (Join-Path $model 'definition/tables') -File -Filter '*.tmdl' -ErrorAction SilentlyContinue |
    Select-String -Pattern '^\s*measure ' | Measure-Object).Count

$content = @"
# Power BI Audit

Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')

## Summary

| Check | Result |
|---|---:|
| JSON files | $($jsonFiles.Count) |
| Invalid JSON files | $($invalidJson.Count) |
| PBIR pages | $($pageFiles.Count) |
| PBIR visuals | $($visualFiles.Count) |
| TMDL files | $($tmdlFiles.Count) |
| Relationships declared | $relationshipLines |
| Measures found | $measureCount |

## Pages and visuals

| Page | Visual count | Visual types |
|---|---:|---|
$($pageRows -join "`n")

## Validation

$(if ($invalidJson.Count -eq 0) { 'PASS: All Power BI JSON files parse successfully.' } else { "FAIL: Invalid JSON files:`n" + ($invalidJson -join "`n") })

## Manual checks still required

- Validate relationship cardinality and filter direction in Power BI Desktop or Authoring MCP.
- Compare KPI measures to SQL reference queries.
- Test slicer and cross-filter interactions on every page.
- Review Arabic/English rendering and capture screenshots.
- Confirm no visual is clipped or empty after refresh.
"@

$outputPath = Join-Path $Root $Output
Set-Content -LiteralPath $outputPath -Value $content -Encoding utf8
Write-Host "Wrote $outputPath"
