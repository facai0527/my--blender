using namespace System.Drawing
param([string]$Tag,[string]$Dest="comparison")
$ErrorActionPreference="Stop"
$base=Split-Path $PSScriptRoot
Add-Type -AssemblyName System.Drawing
function Ink($h) { [SolidBrush]::new([ColorTranslator]::FromHtml("#$h")) }
function TypeFace($face,$size) { [Font]::new($face,$size,[FontStyle]::Bold,[GraphicsUnit]::Pixel) }
$primary=Ink '233A36';$sub=Ink '60746A';$mark=Ink 'A14F37'
$large=TypeFace 'Microsoft YaHei UI' 30
$small=TypeFace 'Microsoft YaHei UI' 19
$num=TypeFace 'Consolas' 17
function PrintSheet($name,$title,$no,$cols,$imw,$imh,$files,$labels){
    $rows=[int]($files.Count/$cols)
    $w=56+$cols*($imw+12);$h=118+$rows*($imh+56)
    $can=[Bitmap]::new($w,$h)
    $g=[Graphics]::FromImage($can)
    $g.Clear([ColorTranslator]::FromHtml('#F6F3E9'))
    $g.TextRenderingHint='AntiAliasGridFit'
    $g.InterpolationMode='HighQualityBicubic'
    $g.DrawString($title,$large,$primary,29,26)
    $g.DrawString("ME    /    FACE STUDIES     $no",$num,$sub,($w-324),39)
    $g.FillRectangle($primary,34,80,($w-68),2)
    for ($i=0;$i -lt $files.Count;$i++){
        $x=34+($i%$cols)*($imw+12);$y=98+[int][math]::Floor($i/$cols)*($imh+56)
        $src=if($Tag -eq '232' -and $files[$i] -in @('FV','OH','OU','Three16','Side16','Three19','Side19')){'233'}else{$Tag}
        $im=[Image]::FromFile("$base/renders/$src/$($files[$i]).png")
        $g.DrawImage($im,[Rectangle]::new($x,$y,$imw,$imh))
        $im.Dispose()
        $g.DrawString(('{0:d2}' -f ($i+1)),$num,$mark,$x,($y+$imh+11))
        $g.DrawString($labels[$i],$small,$primary,($x+37),($y+$imh+6))
    }
    $destPath="$base/$Dest/$name.png"
    if(Test-Path -LiteralPath $destPath){throw "Already exists: $destPath"}
    $can.Save($destPath,[Imaging.ImageFormat]::Png);$can.Dispose();$g.Dispose()
}
$names=1..12 | ForEach-Object {'e{0:d2}' -f $_}
PrintSheet 'expression_sheet' '表情研究   /   十二种情绪' '01' 4 372 402 $names ('自然平静 温柔微笑 开心大笑 惊讶 生气 难过 疑惑 尴尬 得意挑眉 咬牙紧张 调皮坏笑 认真思考'.Split(' '))
PrintSheet 'viseme_sheet' '口型研究   /   发音起点' '02' 3 364 254 ('Rest AA EE OH OU MBP FV L CH'.Split(' ')) @('Rest    自然闭口','AA    大开口','EE    横展','OH    圆张','OU    前收','MBP    双唇压合','FV    齿唇','L    舌尖上抵','CH    微突')
PrintSheet 'face_angles' '侧向复核   /   唇、齿与下颌' '03' 4 300 322 ('Three3 Side3 Three4 Side4 Three10 Side10 Three16 Side16 Three19 Side19 Three20 Side20'.Split(' ')) @('大笑    45°','大笑    90°','惊讶    45°','惊讶    90°','紧张    45°','紧张    90°','OH    45°','OH    90°','FV    45°','FV    90°','L    45°','L    90°')
