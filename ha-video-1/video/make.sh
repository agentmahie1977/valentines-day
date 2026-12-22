#!/bin/bash
# Render frames, level the narration to -14 LUFS (two passes) and join them.
set -e; cd "$(dirname "$0")"; node render.js video
printf "file part%d.mp4\n" 0 1 2 3 > build/list.txt
F="highpass=f=60,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=7"
M=$(ffmpeg -hide_banner -i build/guide.wav -af "$F:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p' | python3 -c "import json,sys;d=json.load(sys.stdin);print(':'.join(f'measured_{k}={d[v]}' for k,v in [('I','input_i'),('TP','input_tp'),('LRA','input_lra'),('thresh','input_thresh')])+':offset='+d['target_offset'])")
ffmpeg -v error -y -f concat -safe 0 -i build/list.txt -i build/guide.wav -map 0:v -map 1:a -c:v copy -af "$F:$M,aresample=48000" -c:a aac -b:a 160k -movflags +faststart -shortest "$1"
echo DONE
