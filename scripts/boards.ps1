using namespace System.Drawing
param([string]$Tag)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
function Row($file,$w,$h,$names){
    $board=[Bitmap]::new(($names.Count*$w),$h)
    $g=[Graphics]::FromImage($board)
    $g.Clear([Color]::WhiteSmoke)
    $g.InterpolationMode=[Drawing2D.InterpolationMode]::HighQualityBicubic
    $i=0
    foreach($name in $names) {
        $im=[Image]::FromFile("$root/renders/$name.png")
        $g.DrawImage($im,[Rectangle]::new(($w*$i),0,$w,$h))
        $im.Dispose()
        $i++
    }
    $board.Save("$root/comparison/$file.png",[Imaging.ImageFormat]::Png)
    $g.Dispose(); $board.Dispose()
}
if($Tag -eq '61'){
    Row '61-face-before-after' 450 450 @('53/face','61/face','53/profile','61/profile')
    Row '61-form-before-after' 378 756 @('53/front','61/front','53/back','61/back')
}else{
    Row "$Tag-body" 450 900 @("$Tag/front","$Tag/right45","$Tag/right","$Tag/back")
    Row "$Tag-face" 592 592 @("$Tag/face","$Tag/head45","$Tag/hair")
    Row "$Tag-cloth" 540 540 @("$Tag/denim","$Tag/fold","$Tag/shoes")
    Row "$Tag-palette" 415 415 @('61/face','70/face','82/face',"$Tag/face")
    Row "$Tag-wash" 415 415 @('70/denim','80/denim','82/denim',"$Tag/denim")
    Row "$Tag-studio" 430 430 @('82/head45',"$Tag/head45","$Tag/profile","$Tag/knuckles")
}
