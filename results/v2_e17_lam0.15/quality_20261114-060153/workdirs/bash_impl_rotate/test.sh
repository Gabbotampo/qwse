set -eu
d=$(mktemp -d)/'l d'; mkdir -p "$d"
for i in 1 2 3 4; do touch -d "$i hours ago" "$d/app $i.log"; done
touch "$d/keep.txt"
bash solution.sh "$d" 2
[ -e "$d/app 1.log" ] && [ -e "$d/app 2.log" ] && [ ! -e "$d/app 3.log" ] && [ ! -e "$d/app 4.log" ] && [ -e "$d/keep.txt" ] || { ls -la "$d"; exit 1; }
bash solution.sh "$d" 0
[ -z "$(ls "$d" | grep '\.log$' || true)" ] || exit 1
echo OK
