set -eu
s=$(mktemp -d)/'src dir'; t=$(mktemp -d)/'dest dir'; mkdir -p "$s" "$t"
echo 1 > "$s/my notes.txt"; echo 2 > "$s/a.txt"; echo 3 > "$s/b.md"
bash solution.sh "$s" "$t"
[ -f "$t/my notes.txt.bak" ] && [ -f "$t/a.txt.bak" ] || { echo missing; ls -la "$t"; exit 1; }
[ ! -e "$t/b.md.bak" ] || { echo copied md; exit 1; }
[ "$(cat "$t/my notes.txt.bak")" = 1 ] || exit 1
e=$(mktemp -d)/empty; mkdir -p "$e"; out=$(mktemp -d)
bash solution.sh "$e" "$out" 2>err.txt
[ -z "$(ls -A "$out")" ] || { echo copied from empty; exit 1; }
echo OK
