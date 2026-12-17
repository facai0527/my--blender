using namespace System.Drawing
param([string]$Tag,[string]$Names='front right right45',[int]$Cols=3,[int]$W=342,[int]$H=684,[string]$Label='bones')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$views=$Names.Split(' ')
$bmp=[Bitmap]::new(($W*$Cols),($H*[int][math]::Ceiling($views.Count/$Cols)))
$g=[Graphics]::FromImage($bmp)
$g.InterpolationMode=[Drawing2D.InterpolationMode]::HighQualityBicubic
$g.Clear([Color]::FromArgb(41,48,53))
$i=0
$font=[Font]::new('Segoe UI',11,[FontStyle]::Bold)
foreach($v in $views){
    $src=if($v.Contains('/')){$v}else{"$Tag/$v"}
    $file="$root/renders/$src.png"
    $im=[Image]::FromFile($file)
    $x=($i%$Cols)*$W;$y=[int][math]::Floor($i/$Cols)*$H
    $g.DrawImage($im,[Rectangle]::new($x,$y,($W-1),($H-1)))
    $g.DrawString($v,$font,[Brushes]::DarkSlateGray,($x+6),($y+5))
    $i++;$im.Dispose()
}
$bmp.Save("$root/comparison/$Tag-$Label.png",[Imaging.ImageFormat]::Png)
$g.Dispose();$bmp.Dispose();$font.Dispose()
