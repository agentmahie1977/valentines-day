#!/bin/bash
# render_all.sh frames_dir python : renders every shot (resumes), stores each scene as small video files and backs them up
cd "$(dirname "$0")"; F=$1; PY=$2; mkdir -p shots $F
for sc in 6:6d,6a,6b,6c,6e 2:2a,2b,2d,2e,2c 1:1a,1b 3:3a,3b,3c 4:4a,4b,4c,4d,4e 5:5a,5b,5c 7:7a,7b,7c,7d 8:8a,8b,8c,8d 9:9a,9b,9c,9d,9e,9f,9g 10:10a,10b,10c,10d,10e 11:11a,11b,11c,11d,11e; do
  n=${sc%%:*}; [ -f shots/done_$n ] && continue
  for k in $(echo ${sc#*:} | tr ',' ' '); do
    [ -f shots/$k.mp4 ] && continue
    if [ $k = 2c ]; then mkdir -p $F/2c; c=$(ls $F/2c | wc -l); [ $c -lt 48 ] && $PY look.py -- $F/2c 1280 720 8 $((c>0?c-1:0)) 48 1 48 >> $F/log.txt 2>&1
    else $PY shots.py -- $F 1280 720 8 $k >> $F/log.txt 2>&1 || { echo FAIL $k; exit 1; }; cp $F/$k/a.json shots/$k.json; fi
    ffmpeg -v error -y -framerate 12.5 -i $F/$k/%04d.png -c:v libx264 -crf 12 -preset slow -pix_fmt yuv444p shots/$k.mp4 && echo "$(date +%H:%M) $k"
  done
  touch shots/done_$n; git add shots && git commit -q -m "Save rendered 3D shots, scene $n" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01FvCEKsKGWCFvs8LjCPfc7z" -- shots && for i in 1 2 3; do git push -q origin claude/great-clarke-n4lvl5 && break; sleep 10; done
done
echo ALLDONE
