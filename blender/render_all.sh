#!/bin/bash
# usage: render_all.sh <python with bpy> <out dir> [names...]   final renders, one after another (they share the GPU)
PY=$1; R=$2; shift 2
# The scenes run from this folder, so make the caller's relative paths absolute first.
case $PY in /*) ;; */*) PY=$PWD/$PY ;; esac
mkdir -p "$R" && R=$(cd "$R" && pwd) && cd "$(dirname "$0")" || exit 1
want="${*:-hero hero-base hero-lever flight-desktop hero-m hero-m-base hero-m-lever flight-mobile og tray bank bank-done bank-slide loupe connect connect-m toast toast-slice objects}"
for n in $want; do
  case $n in
    hero) a="hero.py 5120 3680 96 desktop" ;; hero-m) a="hero.py 1755 2100 96 mobile" ;;
    hero-m-*) a="hero.py 1755 2100 96 mobile ${n#hero-m-}" ;; hero-*) a="hero.py 5120 3680 96 desktop ${n#hero-}" ;;
    flight-desktop) a="flight_bake.py 3840 96 desktop" ;; flight-mobile) a="flight_bake.py 1755 96 mobile" ;;
    og) a="hero.py 1200 630 160 og" ;;
    tray) a="tray.py 3800 3800 80" ;;
    bank) a="bank.py 5200 3600 80 base" ;; bank-done) a="bank.py 5200 3600 80 done" ;; bank-slide) a="bank.py 5200 3600 80 slide" ;;
    loupe) a="loupe.py 3000 2450 96" ;;
    connect) a="connect.py 5120 3060 96" ;; connect-m) a="connect.py 1755 2115 96 mobile" ;;
    toast) a="toast.py 5120 3400 96 base" ;; toast-slice) a="toast.py 5120 3400 96 toast" ;;
    objects) a="objects.py 2800 1400 96" ;;
    *) echo "unknown: $n"; exit 1 ;;
  esac
  set -- $a; s=$1; shift
  case $n in flight-*) o=$R/$n ;; *) o=$R/$n.png ;; esac      # flight_bake.py fills a folder
  "$PY" "$s" "$o" "$@" 2>&1 | grep -E "^(RENDERED|BAKED|.*Error)"
done
