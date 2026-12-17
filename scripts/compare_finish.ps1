using namespace System.Drawing
param([string]$Tag='92')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$ref=[Image]::FromFile((Get-ChildItem -LiteralPath "$root/reference" -Filter '*三视图.png')[0].FullName)
$look=[Image]::FromFile((Get-ChildItem -LiteralPath "$root/reference" -Filter '*定格黏土.png')[0].FullName)
$bmp=[Bitmap]::new(1788,596)
$g=[Graphics]::FromImage($bmp)
$g.Clear([Color]::FromArgb(249,240,230))
$g.InterpolationMode=[Drawing2D.InterpolationMode]::HighQualityBicubic
$x=0
foreach($v in @(@('front',331,230),@('right',766,137),@('back',1205,230))){
    $half=$v[2]
    $pad=[int]((260-$half)*596/1040)
    $target=[Rectangle]::new(($x+$pad),4,(298-2*$pad),587)
    $g.DrawImage($ref,$target,[int]($v[1]-$half),0,[int](2*$half),1024,[GraphicsUnit]::Pixel)
    $im=[Image]::FromFile("$root/renders/$Tag/$($v[0]).png")
    $g.DrawImage($im,[Rectangle]::new(($x+298),0,298,596))
    $im.Dispose()
    $x+=596
}
$bmp.Save("$root/comparison/$Tag-reference.png",[Imaging.ImageFormat]::Png)
$g.Dispose();$bmp.Dispose();$ref.Dispose()
$bmp=[Bitmap]::new(1244,656)
$g=[Graphics]::FromImage($bmp)
$g.InterpolationMode=[Drawing2D.InterpolationMode]::HighQualityBicubic
$g.DrawImage($look,[Rectangle]::new(0,0,590,656))
$im=[Image]::FromFile("$root/renders/$Tag/bust.png")
$g.DrawImage($im,[Rectangle]::new(590,0,654,656))
$bmp.Save("$root/comparison/$Tag-style.png",[Imaging.ImageFormat]::Png)
$g.Dispose();$bmp.Dispose();$im.Dispose();$look.Dispose()
