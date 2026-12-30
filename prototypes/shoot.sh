#!/bin/bash
# usage: shoot.sh <dir with shot.mjs> <width> [width...]   captures both directions in parallel
D=$1; shift; H=$(cd "$(dirname "$0")" && pwd); cd "$D" || exit 1
for d in a b; do for w in "$@"; do s=1; [ "$w" -lt 600 ] && s=2; echo "$d $w $(node shot.mjs "file://$H/$d/index.html" "$H/captures/$d-$w" "$w" 2400 light $s)" & done; done; wait
