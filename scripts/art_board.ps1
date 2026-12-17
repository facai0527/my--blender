using namespace System.Drawing
param([string]$Tag, [string]$Views="head45 profile reverse", [int]$W=368)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$style=(Get-ChildItem "$root/reference" -Filter '*定格黏土.png')[0].FullName
function board($id,$images,$w,$h,$crop){
    $bmp=[Bitmap]::new(($w*$images.Count),$h)
    $g=[Graphics]::FromImage($bmp)
    $g.InterpolationMode=[Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.Clear([Color]::FromArgb(225,225,213))
    $x=0
    foreach($view in $images){
        $file=if($view -eq 'REF'){$style}else{"$root/renders/$view.png"}
        $im=[Image]::FromFile($file)
        $sq=$im.Height
        $a=if($view -eq 'REF'){$crop[0]}else{$crop[1]}
        $ch=$sq*$a[1]
        $cw=$ch*$w/$h
        $g.DrawImage($im,[Rectangle]::new($x,0,$w,$h),[int](($im.Width-$cw)*.5),[int]($sq*$a[0]),[int]$cw,[int]$ch,[GraphicsUnit]::Pixel)
        $im.Dispose()
        $x+=$w
    }
    $bmp.Save("$root/comparison/$Tag-$id.png",[Imaging.ImageFormat]::Png)
    $bmp.Dispose();$g.Dispose()
}
$imgs=@('REF','92/bust',"$Tag/bust")
board 'bust' $imgs $W ([int]($W*1.112)) @(@(0,1),@(.013,.981))
$list=@($Views.Split(' ') | ForEach-Object {if($_.Contains('/')){$_}else{"$Tag/$_"}})
board 'turn' $list 320 320 @(@(0,1),@(0,1))
if($W -ge 480){
    board 'hair' $imgs $W ([int]($W*.63)) @(@(0,.354),@(.03,.354))
    board 'mask' $imgs $W ([int]($W*.81)) @(@(.24,.41),@(.27,.398))
}
if(Test-Path -LiteralPath "$root/renders/$Tag/front.png"){
    board 'fit' @('92/front',"$Tag/front",'92/right',"$Tag/right",'92/back',"$Tag/back") 224 448 @(@(0,1),@(0,1))
}
if(Test-Path -LiteralPath "$root/renders/$Tag/smile.png"){
    board 'expression' @("$Tag/face","$Tag/smile") 402 402 @(@(0,1),@(0,1))
}
