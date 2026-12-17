param([string]$Tag='253',[string]$BaseName='expression_test')
$ErrorActionPreference='Stop'
$base=Split-Path $PSScriptRoot
foreach($i in 1..192){
    $p=Join-Path $base ('renders/{0}/f_{1:d4}.png' -f $Tag,$i)
    if(!(Test-Path -LiteralPath $p) -or (Get-Item -LiteralPath $p).Length -lt 4096){throw "Missing frame $i"}
}
$file="$base/renders/$BaseName.mp4"
& ffmpeg -v error -n -nostdin -framerate 24 -start_number 1 -i "$base/renders/$Tag/f_%04d.png" -frames:v 192 -vf "scale=320:352:out_color_matrix=bt709,setsar=1,format=yuv420p" -an -c:v libx264 -crf 14 -preset veryfast -color_primaries bt709 -colorspace bt709 -color_trc bt709 -movflags +faststart -threads 4 $file
if($LASTEXITCODE -ne 0){throw 'H.264 encode failed'}
& ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,duration,nb_read_frames:format=filename,size -of json $file
if($LASTEXITCODE -ne 0){throw 'MP4 decode check failed'}
& ffmpeg -v error -n -nostdin -re -i $file -vf "scale=120:132:flags=lanczos,tile=8x6:nb_frames=48:padding=1:color=0x233A36" -fps_mode passthrough -frames:v 4 -threads 1 "$base/comparison/$($BaseName)_motion_%02d.png"
if($LASTEXITCODE -ne 0){throw 'Sequence review failed'}
