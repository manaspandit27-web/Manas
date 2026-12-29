# sheet.sh film tag t1,t2,...  -> renders in 4 parallel chunks and tiles
f=$1; IFS=, read -ra T <<< "$2"; rm -f ../out/z_*.jpg; n=${#T[@]}
for k in 0 1 2; do s=""; for ((i=k;i<n;i+=3)); do s="$s,${T[$i]}"; done; [ -n "$s" ] && timeout 75 python $f.py still z_$k ${s:1} 2>&1 | grep -vE "^[0-9.]+ [0-9.]+$|path m" & done; wait
L=""; for ((i=0;i<n;i++)); do p=../out/z_$((i%3))_$(printf %02d $((i/3))).jpg; [ -f $p ] && L="$L $p"; done
montage $L -tile 4x -geometry 640x360+3+3 -background black ../out/sheet.jpg
