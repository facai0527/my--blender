param([string]$Take='201',[string]$Dest='renders')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$png=Join-Path $root "renders/$Take/g_%04d.png"
$out=Join-Path $root $Dest
$chain='scale=720:900:out_color_matrix=bt709,setsar=1,format=yuv420p'
$codec=@('-an','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart','-threads','4')
foreach($i in 1..120){
    $p=Join-Path $root ('renders/{0}/g_{1:d4}.png' -f $Take,$i)
    if(!(Test-Path -LiteralPath $p)){throw "Missing frame $i"}
}
foreach($name in @('greeting_24fps','greeting_stopmotion')){
    $filter=$chain
    if($name -eq 'greeting_stopmotion'){
        # PNG frames are numbered from 1; ffmpeg's n is zero-based.
        # Reuse the validated odd exposures, including the very last pair.
        $filter='select=not(mod(n\,2)),fps=24:start_time=0,tpad=stop_mode=clone:stop=2,'+$chain
    }
    $file=Join-Path $out "$name.mp4"
    & ffmpeg -v error -nostdin -n -framerate 24 -start_number 1 -i $png -vf $filter -frames:v 120 @codec $file
    if($LASTEXITCODE -ne 0){throw "Encoding failed: $name"}
    & ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,duration,nb_read_frames:format=filename,size -of json $file
    if($LASTEXITCODE -ne 0){throw "Check failed: $name"}
}
$cmp=Join-Path $root 'comparison/greeting_side_by_side.mp4'
& ffmpeg -v error -nostdin -n -i "$out/greeting_24fps.mp4" -i "$out/greeting_stopmotion.mp4" -filter_complex '[0:v]scale=432:540[l];[1:v]scale=432:540[r];[l][r]hstack=inputs=2' @codec $cmp
if($LASTEXITCODE -ne 0){throw 'Side by side encoding failed'}
