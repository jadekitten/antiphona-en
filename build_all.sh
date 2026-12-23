#!/bin/sh
# full rebuild: text -> prologue images -> lyric sheets -> logo/UI labels/icons/SFO -> (videos) -> ISO
# version number: tools/version.py
# Videos are slow; they are rebuilt only with  sh build_all.sh video
set -e
cd /h/work/antiphona_tl
[ -f script_jp.json ] || python -I tools/dump_script.py   # Japanese script from your dump (not in the repo)
python -I tools/insert.py > build/insert_log.txt
python -I tools/prologue.py
python -I tools/lyrics.py | tail -1
python -I tools/cards.py                 # chapter title cards
python -I tools/maplabels.py             # world-map place names + chapter headers
python -I tools/uilabels.py              # menu/UI word atlases (system.p #1 #2 #6 #7)
python -I tools/logo.py                  # English title logo -> build/logo_en.png
python -I tools/imgtext.py               # UI labels, logo, version stamp
python -I tools/icon.py                  # ICON0.PNG
python -I tools/saveicon.py              # save-data banners (Icon.p, IconC.p, IconM.p, inst.p)
python -I tools/icon1.py | tail -1       # ICON1.PMF (animated icon)
python -I tools/sfo.py                   # PARAM.SFO title + version
python -I tools/eboot.py                 # EBOOT strings: save screens, chapter titles, place names
if [ "$1" = video ]; then
  for n in musical05 musical09; do
    python -I tools/pmf_caps.py $n          # caption timing/alpha (text in tl/video/${n}_caps.json)
    python -I tools/pmf_sub.py $n
    python -I tools/pmf_mux.py $n
  done
  python -I tools/staff_roll.py           # rebuild the scrolling JP credits roll (build/staff)
  python -I tools/staff_en.py staffl staffl2   # English credits (text in tl/video/staff_credits.json)
  python -I tools/pmf_mux.py staffl; python -I tools/pmf_mux.py staffl2
fi
python -I tools/build_iso.py | tail -1
