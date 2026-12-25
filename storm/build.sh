# build.sh texdir W H score.wav out.mp4   (needs STORM=path to the compiled renderer; make textures first with art.js and points.py)
T=$1 W=$2 H=$3 A=$4 O=$5; d=$O.parts; rm -rf "$d"; mkdir -p "$d"
seq 0 60 1080 | xargs -P4 -I{} sh -c '"$STORM" "$0" "$1" "$2" 60 24 {} $(({}+60)) 1 1 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s $1x$2 -r 60 -i - -c:v libx264 -preset veryfast -qp 8 -pix_fmt yuv444p -threads 1 "$3/$(printf %04d {}).mkv" && echo part {} done $(date +%T)' "$T" $W $H "$d"
for f in "$d"/*.mkv; do echo "file $(basename "$f")"; done > "$d/list"
ffmpeg -v error -y -f concat -i "$d/list" -i "$A" -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset slow -crf 17 -maxrate 24M -bufsize 48M -c:a aac -b:a 256k -movflags +faststart -t 19 "$O" && echo FILM DONE
