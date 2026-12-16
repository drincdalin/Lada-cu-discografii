# Șterge din folderul date/ fișierele vechi, pe care data.js nu le mai folosește.
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$t = Get-Content -Raw -Encoding UTF8 (Join-Path $root 'data.js')
$m = [regex]::Match($t, '"v":\{([^}]*)\}')
$keep = @{}
foreach ($x in [regex]::Matches($m.Groups[1].Value, '"([^"]+)":"([0-9a-f]+)"')) {
  $k = $x.Groups[1].Value; if ($k -eq '_piese') { $k = 'piese' }
  $keep["$k.$($x.Groups[2].Value).json"] = 1
}
if ($keep.Count -lt 2) { Write-Host 'Nu gasesc lista de fisiere in data.js, nu sterg nimic.'; exit }
$n = 0
Get-ChildItem (Join-Path $root 'date') -Filter *.json | Where-Object { -not $keep.ContainsKey($_.Name) } | ForEach-Object { Write-Host "Sterg $($_.Name)"; Remove-Item $_.FullName; $n++ }
Write-Host "Gata. Am sters $n fisiere vechi; au ramas $($keep.Count)."
