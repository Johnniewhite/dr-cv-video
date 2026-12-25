# stills.sh texdir W H samples out.jpg cols thumbwidth t1 t2 ... (four at a time)
T=$1 W=$2 H=$3 N=$4 O=$5 C=$6 TW=$7; shift 7; d=$(mktemp -d); i=100
for t in "$@"; do i=$((i+1)); echo "$i $t"; done | xargs -P4 -L1 sh -c 'f=$(python3 -c "print(round($6*60))"); '"$STORM"' $1 $2 $3 60 $4 $f $((f+1)) 1 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s $2x$3 -i - $0/$5.png' $d $T $W $H $N
n=$#; ffmpeg -v error -y -pattern_type glob -i "$d/*.png" -vf "scale=$TW:-1:flags=area,tile=${C}x$(( (n+C-1)/C )):padding=4" -frames:v 1 -q:v 3 $O; rm -r $d
