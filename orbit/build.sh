#!/bin/sh
# sh build.sh assets_dir W H fps score.wav out.mp4   (PY = a python with opencv, numpy and pillow)
set -e; D=$(cd "$(dirname "$0")" && pwd); P=$6.parts; export PY=${PY:-python3}; mkdir -p "$P"; N=$($PY -c "print(int(27.5*$4))"); : > "$P/list"
for i in $(seq -w 0 23); do echo "file '$P/$i.mp4'" >> "$P/list"; done
seq 0 23 | xargs -P4 -I{} sh -c 'a=$(('$N'*{}/24)); b=$(('$N'*({}+1)/24)); $PY "'$D'/film.py" "'$1'" '$2' '$3' '$4' "'$P'/$(printf %02d {}).mp4" $a $b && echo "part {} done $(date +%T)"'
ffmpeg -v error -y -f concat -safe 0 -i "$P/list" -i "$5" -c:v copy -c:a aac -b:a 256k -movflags +faststart -t 27.5 "$6"; echo FILM DONE
