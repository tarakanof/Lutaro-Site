#!/bin/bash
# usage: render_all.sh <python with bpy> <out dir> [names...]   final renders, one after another (they share the GPU)
PY=$1; R=$2; shift 2
# The scenes run from this folder, so make the caller's relative paths absolute first.
case $PY in /*) ;; */*) PY=$PWD/$PY ;; esac
mkdir -p "$R" && R=$(cd "$R" && pwd) && cd "$(dirname "$0")" || exit 1
want="${*:-hero hero-m og tray bank bank-done bank-slide loupe connect connect-m toast toast-slice objects}"
for n in $want; do
  case $n in
    hero) a="hero.py 2560 1840 96" ;; hero-m) a="hero.py 1170 1400 96 mobile" ;; og) a="hero.py 1200 630 160 og" ;;
    tray) a="tray.py 1700 1700 80" ;;
    bank) a="bank.py 2600 1800 80 base" ;; bank-done) a="bank.py 2600 1800 80 done" ;; bank-slide) a="bank.py 2600 1800 80 slide" ;;
    loupe) a="loupe.py 1800 1470 96" ;;
    connect) a="connect.py 2560 1530 96" ;; connect-m) a="connect.py 1170 1410 96 mobile" ;;
    toast) a="toast.py 2560 1700 96 base" ;; toast-slice) a="toast.py 2560 1700 96 toast" ;;
    objects) a="objects.py 2800 1400 96" ;;
    *) echo "unknown: $n"; exit 1 ;;
  esac
  set -- $a; s=$1; shift
  "$PY" "$s" "$R/$n.png" "$@" 2>&1 | grep -E "^(RENDERED|LIP|.*Error)"
done
