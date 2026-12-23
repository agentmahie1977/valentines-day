#!/bin/bash
# finish.sh shot_videos_dir out.mp4 : joins the assembled shots and adds the approved narration (same sound settings as ../video/make.sh)
set -e; cd "$(dirname "$0")"; O=$(realpath $1); OUT=$(realpath -m $2); G=../video/build/guide.wav
for k in 1a 1b 2a 2b 2c 2d 2e 3a 3b 3c 4a 4b 4c 4d 4e 5a 5b 5c 6a 6b 6c 6d 6e 7a 7b 7c 7d 8a 8b 8c 8d 9a 9b 9c 9d 9e 9f 9g 10a 10b 10c 10d 10e 11a 11b 11c 11d 11e; do [ -s $O/$k.mp4 ] || { echo missing $k; exit 1; }; echo "file '$O/$k.mp4'"; done > $O/list.txt
F="highpass=f=60,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=7"
M=$(ffmpeg -hide_banner -i $G -af "$F:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p' | python3 -c "import json,sys;d=json.load(sys.stdin);print(':'.join(f'measured_{k}={d[v]}' for k,v in [('I','input_i'),('TP','input_tp'),('LRA','input_lra'),('thresh','input_thresh')])+':offset='+d['target_offset'])")
ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -i $G -map 0:v -map 1:a -c:v copy -af "$F:$M,aresample=48000" -c:a aac -b:a 160k -movflags +faststart "$OUT"; echo DONE
