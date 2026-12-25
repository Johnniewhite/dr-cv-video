#!/bin/sh
# finish.sh picture.mkv score.wav out.mp4 : final encode with sound
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -profile:v high -pix_fmt yuv420p \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 \
 -c:a aac -b:a 320k -t 50.1833 -movflags +faststart "$3"
