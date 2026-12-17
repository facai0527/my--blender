using namespace System.Drawing
param([string]$Tag)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$ref=[Image]::FromFile((Get-ChildItem "$root/reference/*.png")[0].FullName)
$folder=Join-Path $root "renders/$Tag"
function Board($w,$h){
    $script:canvas=[Bitmap]::new($w,$h)
    $script:g=[Graphics]::FromImage($canvas)
    $g.Clear([Color]::FromArgb(246,246,246))
    $g.InterpolationMode=[Drawing2D.InterpolationMode]::HighQualityBicubic
}
function Place($name,$x,$y,$w,$h){
    $im=[Image]::FromFile("$folder/$name.png")
    $g.DrawImage($im,[Rectangle]::new($x,$y,$w,$h))
    $im.Dispose()
}
function Reference($cx,$y,$w,$h,$close){
    $size=1040; $top=-7
    if($close){$size=292; $top=7}
    $span=$size*$w/$h
    $trim=if($cx -eq 766){60}else{0}
    $g.DrawImage($ref,[Rectangle]::new(($script:x+$trim),$y,($w-2*$trim),$h),[int]($cx-$span/2+$trim*$size/$h),$top,[int]($span-2*$trim*$size/$h),$size,[GraphicsUnit]::Pixel)
}
function Save($suffix) {
    $canvas.Save("$root/comparison/$Tag-$suffix.png",[Imaging.ImageFormat]::Png)
    $g.Dispose(); $canvas.Dispose()
}
Board 1680 932
$x=0
foreach($item in @(@('front',331),@('right',766),@('back',1205))){
    Reference $item[1] 0 280 560 $false
    Place $item[0] ($x+280) 0 280 560
    $x+=560
}
Place left45 0 582 164 328
$x=1508
$x=164
Reference 331 560 327 372 $true
Place face 491 560 372 372
$x=863
Reference 777 560 327 372 $true
Place profile 1162 560 372 372
Place right45 1516 582 164 328
Save 'check'
Board 2000 800
$x=0
foreach($name in 'left45','front','right45','right','back'){
   Place $name $x 0 400 800
   $x+=400
}
Save 'turn'
if(Test-Path -LiteralPath "$folder/head45.png"){
    Board 1470 490
    Place face 0 0 490 490
    Place head45 490 0 490 490
    Place profile 980 0 490 490
    Save 'portrait'
    Board 1960 490
    Place neckline 0 0 490 490
    Place collar 490 0 490 490
    Place hand 980 0 490 490
    Place kicks 1470 0 490 490
    Save 'details'
}
$ref.Dispose()
