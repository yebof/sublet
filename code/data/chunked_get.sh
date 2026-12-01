#!/usr/bin/env bash
# chunked_get.sh <url> <size> <dest> [chunks]
# Parallel HTTP range download with per-chunk resume (for hosts that throttle each connection, e.g. GitHub releases).
url=$1; size=$2; dest=$3; n=${4:-16}
[ -f "$dest.done" ] && { echo "skip $dest"; exit 0; }
part=$(( size / n + 1 )); dir=$dest.parts; mkdir -p "$dir"
fetch() {
  local i=$1 a=$(( $1 * part )) b=$(( ($1 + 1) * part - 1 ))
  [ $b -ge $size ] && b=$(( size - 1 ))
  local want=$(( b - a + 1 )) f=$dir/$i have
  touch "$f"
  while :; do
    have=$(stat -c %s "$f")
    [ "$have" -ge "$want" ] && return 0
    curl -sfL --max-time 900 -r $(( a + have ))-$b "$url" >> "$f" || sleep 5
  done
}
for i in $(seq 0 $((n-1))); do fetch "$i" & done
wait
for i in $(seq 0 $((n-1))); do cat "$dir/$i"; done > "$dest.tmp"
if [ "$(stat -c %s "$dest.tmp")" -eq "$size" ]; then
  mv "$dest.tmp" "$dest"; rm -rf "$dir"; touch "$dest.done"; echo "OK $dest"
else
  echo "SIZE MISMATCH $dest"
fi
