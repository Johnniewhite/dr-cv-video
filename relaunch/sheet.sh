#!/bin/sh
# sheet.sh dir out cols rows w h
cd "$1" && for f in *.jpg; do n=$(python3 -c "print('%08.3f.jpg'%float('${f%.jpg}'))"); [ "$f" = "$n" ] || mv "$f" "$n"; done; ffmpeg -v error -y -pattern_type glob -i '*.jpg' -vf "scale=$5:$6,tile=$3x$4:padding=6" -frames:v 1 "$2"
