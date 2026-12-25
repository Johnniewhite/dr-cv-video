#!/bin/sh
# build.sh W H outdir : renders the picture in parallel segments
D=$(cd "$(dirname "$0")"; pwd); : "${POST:=$D/post}"; export POST OMP_NUM_THREADS=2
[ -x "$POST" ] || gcc -O3 -march=native -ffast-math -fopenmp "$D/post.c" -o "$POST" -lm
i=0; rm -f "$3"/list.txt
for r in "0 5" "5 7.5" "7.5 10" "10 19"; do set -- "$1" "$2" "$3" $r
 echo "file '$3/s$i.mkv'" >> "$3/list.txt"; echo "$3/s$i.mkv $1 $2 60 6 $4 $5"; i=$((i+1)); done | xargs -P 4 -L 1 node "$D/render.js"
ffmpeg -v error -y -f concat -safe 0 -i "$3/list.txt" -c copy "$3/picture.mkv" && echo PICTURE DONE
