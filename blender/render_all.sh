#!/bin/bash
# usage: render_all.sh <python with bpy> <out dir> [names...]   final renders, one after another (they share the GPU)
PY=$1; R=$2; shift 2
# The scenes run from this folder, so make the caller's relative paths absolute first.
case $PY in /*) ;; */*) PY=$PWD/$PY ;; esac
mkdir -p "$R" && R=$(cd "$R" && pwd) && cd "$(dirname "$0")" || exit 1
want="${*:-hero hero-base hero-lever flight-desktop hero-m hero-m-base hero-m-lever flight-mobile og tray dropin dropin-done dropin-slide dropin-m dropin-m-done dropin-m-slide loupe loupe-m loupe-phone loupe-m-phone follow-base follow-all follow-before follow-bead follow-only follow-glass follow-dial follow-phone follow-m-base follow-m-all follow-m-before follow-m-bead follow-m-only follow-m-glass follow-m-phone connect connect-m toast toast-slice objects viewer-on viewer-off viewer-down viewer-keys-0 viewer-keys-1 viewer-keys-2 viewer-keys-3 viewer-keys-4 viewer-slide-capegold viewer-slide-bluehour viewer-slide-morningfog share share-m viewer-m-on viewer-m-off viewer-m-down viewer-m-slide-capegold viewer-m-slide-bluehour viewer-m-slide-morningfog patient help-start help-connect help-fix help-camera help-library help-pro help-more help-cameras help-letter viewer-text}"
for n in $want; do
  case $n in
    hero) a="hero.py 5120 3680 96 desktop" ;; hero-m) a="hero.py 1755 2100 96 mobile" ;;
    hero-m-*) a="hero.py 1755 2100 96 mobile ${n#hero-m-}" ;; hero-*) a="hero.py 5120 3680 96 desktop ${n#hero-}" ;;
    flight-desktop) a="flight_bake.py 3840 96 desktop" ;; flight-mobile) a="flight_bake.py 1755 96 mobile" ;;
    og) a="hero.py 1200 630 160 og" ;;
    tray) a="tray.py 3800 3800 80" ;;
    dropin) a="dropin.py 4600 5020 80 wide base" ;; dropin-m) a="dropin.py 1560 2400 80 phone base" ;;
    dropin-m-*) a="dropin.py 1560 2400 80 phone ${n#dropin-m-}" ;; dropin-*) a="dropin.py 4600 5020 80 wide ${n#dropin-}" ;;
    loupe) a="loupe.py 3600 2400 96" ;; loupe-m) a="loupe.py 1700 3190 96 mobile" ;;
    loupe-phone) a="loupe.py 2100 1400 96 phone" ;; loupe-m-phone) a="loupe.py 1360 2552 96 mobile phone" ;;
    follow-dial) a="follow.py 1400 1400 96 desktop dial 0" ;;
    follow-phone) a="follow.py 3300 2070 72 desktop phone" ;; follow-m-phone) a="follow.py 1560 1430 96 mobile phone" ;;
    follow-m-*) a="follow.py 1560 1430 96 mobile ${n#follow-m-}" ;; follow-*) a="follow.py 4400 2760 96 desktop ${n#follow-}" ;;
    connect) a="connect.py 5120 3060 96" ;; connect-m) a="connect.py 1755 2115 96 mobile" ;;
    toast) a="toast.py 5120 3400 96 base" ;; toast-slice) a="toast.py 5120 3400 96 toast" ;;
    share) a="share.py 2800 2296 128" ;; share-m) a="share.py 1300 1478 128 mobile" ;;
    viewer-text) a="viewer.py 1600 1440 128 desktop text" ;;
    viewer-m-slide-*) a="viewer.py 1240 2480 96 mobile slide ${n#viewer-m-slide-}" ;; viewer-m-*) a="viewer.py 1240 2480 96 mobile ${n#viewer-m-}" ;;
    viewer-slide-*) a="viewer.py 2840 2556 96 desktop slide ${n#viewer-slide-}" ;; viewer-keys-*) a="viewer.py 2840 2556 96 desktop keys ${n#viewer-keys-}" ;;
    viewer-*) a="viewer.py 2840 2556 96 desktop ${n#viewer-}" ;;
    help-cameras) a="help.py 1800 1120 128 cameras" ;; help-letter) a="help.py 1800 1280 128 letter" ;; help-*) a="help.py 1280 1120 128 ${n#help-}" ;;
    objects) a="objects.py 2800 1400 96" ;; patient) a="patient.py 1500 1200 128" ;;
    *) echo "unknown: $n"; exit 1 ;;
  esac
  set -- $a; s=$1; shift
  case $n in flight-*) o=$R/$n ;; *) o=$R/$n.png ;; esac      # flight_bake.py fills a folder
  "$PY" "$s" "$o" "$@" 2>&1 | grep -E "^(RENDERED|BAKED|.*Error)"
done
