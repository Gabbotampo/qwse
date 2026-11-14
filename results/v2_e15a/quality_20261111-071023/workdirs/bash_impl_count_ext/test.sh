set -eu
d=$(mktemp -d)
mkdir -p "$d/sub dir/deep"
touch "$d/a.txt" "$d/b.TXT" "$d/sub dir/c.txt" "$d/sub dir/my file.md" "$d/sub dir/deep/x.tar.gz" "$d/README" "$d/sub dir/deep/Makefile"
got=$(bash solution.sh "$d")
want=$(printf '%s\n' 'txt 3' '(none) 2' 'gz 1' 'md 1')
if [ "$got" != "$want" ]; then echo "got:"; echo "$got"; exit 1; fi
if bash solution.sh "$d/nope" 2>/dev/null; then echo 'no error on missing dir'; exit 1; fi
echo OK
