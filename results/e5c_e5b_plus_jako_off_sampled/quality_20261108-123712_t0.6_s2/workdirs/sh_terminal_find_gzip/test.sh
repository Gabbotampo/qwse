set -eu
export LOGDIR=$(mktemp -d)
mkdir -p "$LOGDIR/a b"
mk() { head -c "$2" /dev/zero > "$1"; touch -d "$3" "$1"; }
mk "$LOGDIR/a b/big new.log" 2097152 '1 day ago'
mk "$LOGDIR/big_old.log" 2097152 '10 days ago'
mk "$LOGDIR/small.log" 102400 '1 day ago'
mk "$LOGDIR/big.txt" 2097152 '1 day ago'
bash solution.sh
[ -f "$LOGDIR/a b/big new.log.gz" ] && [ -f "$LOGDIR/a b/big new.log" ] || { echo 'not compressed or original removed'; exit 1; }
for x in big_old.log small.log big.txt; do [ ! -e "$LOGDIR/$x.gz" ] || { echo "wrongly compressed $x"; exit 1; }; done
echo OK
