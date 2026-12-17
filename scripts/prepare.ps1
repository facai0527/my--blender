$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
foreach ($dir in 'reference','models','renders','comparison','versions','docs') {
    [void][IO.Directory]::CreateDirectory((Join-Path $root $dir))
}
$ref = 'D:\111\tulou\clay_portrait\reference'
foreach ($name in '黏土角色-建模三视图.png','黏土角色-三视图参考.blend') {
    $source = Join-Path $ref $name
    $dest = Join-Path (Join-Path $root 'reference') $name
    if (!(Test-Path -LiteralPath $dest)) { [IO.File]::Copy($source,$dest,$false) }
    $hash = (Get-FileHash -LiteralPath $dest).Hash
    if ($hash -ne (Get-FileHash -LiteralPath $source).Hash) { throw "Different copy: $dest" }
    [PSCustomObject]@{File=$name; SHA256=$hash; Bytes=(Get-Item -LiteralPath $dest).Length} | Format-List
}
