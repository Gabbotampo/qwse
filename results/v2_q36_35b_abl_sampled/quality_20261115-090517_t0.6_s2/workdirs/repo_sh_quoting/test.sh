set -eu
d=$(mktemp -d)/'my data'; mkdir -p "$d/sub"
touch "$d/a.log" "$d/sub/b.log" "$d/c.txt" "$d/x.log.txt"
cd "$d"; touch zzz.log; cd - >/dev/null
out=$(bash bin/report.sh "$d")
want=$(printf 'logs: 3\ntxt: 2')
[ "$(echo "$out" | tr -s ' ')" = "$want" ] || { echo "got: $out"; exit 1; }
echo OK
