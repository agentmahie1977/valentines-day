#!/bin/bash
# render_half.sh frames_dir python : after render_all.sh, renders the true in-between frames of the fast shots (resumes)
cd "$(dirname "$0")"; until [ -f shots/done_11 ]; do sleep 20; done
for k in 6d 1a 4d 10d 7b 10a; do
  [ -f shots/${k}_half.mp4 ] && continue
  $2 shots.py -- $1 1280 720 8 $k half >> $1/log.txt 2>&1 || { echo FAIL $k; exit 1; }
  ffmpeg -v error -y -framerate 12.5 -i $1/$k/h%04d.png -c:v libx264 -crf 12 -preset slow -pix_fmt yuv444p shots/${k}_half.mp4 && echo "$(date +%H:%M) $k half"
done
echo ALLDONE
