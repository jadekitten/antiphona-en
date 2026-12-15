# Antiphona no Seikahime (ULJS00229) – English translation project

## Layout
- `iso/` – files extracted from the original ISO (untouched original stays in `H:\work`).
- `raw/` – 10,119 files unpacked from `PSP_GAME/USRDIR/VOL1.DAT` (index `VOL1.odi`, list in `manifest.tsv`).
- `dec/` – every file with OOCH compression removed (plus copies of the uncompressed ones).
- `dec2/` – OOCH blocks nested inside other files, decompressed (`<file>@<offset>.bin`).
- `script_jp.json` / `script_jp.tsv` – the extracted Japanese script (9,906 strings, ~216k chars).
- `charmap.json`, `sheet_labels.json` – glyph tables (one per font sheet).

## Formats (reverse-engineered)
- **VOL1.odi**: header `oo_disk_image___`; 40-byte entries = name[32], u32 offset, u32 size.
  Folder entries have no dot in the name; files follow their folder.
- **OOCH** (`nspOO::clsOOLZSS`): header size = u16 @6 (0x800 or 0x40), u32 compressed size @8,
  u32 raw size @0xC. MSB-first bitstream: flag 0 → 8-bit literal; flag 1 → 8-bit distance (1..255,
  back from current output) + 8-bit length. `tools/c/ooch.exe d|c` decodes/encodes (round-trip verified).
- **pack**: container (`'pack'`, u16 count, u16 version, type bytes, ids, …) – layout only partly decoded.
- **Text**: array of u32 per character: high u16 = glyph index, low u16 = 0.
  Control entries have low u16 = 1: high 0 = end of string, high 2 = newline.
- **Font**: 8bpp GIM sheet 512×(21·rows), 14×21 cells, 36 per row; glyph index = cell index.
  Each map/system file carries its own sheet with its own order (symbols, kana, kanji sorted by Unicode),
  so every string must be decoded/encoded with the sheet stored in the same file.

## Tools (`tools/`)
- `odi_list.py`, `odi_extract.py` – archive index / extraction.
- `c/ooch.c` – OOCH codec (build with MSVC: `cl /O2 ooch.c`).
- `gim.py` – GIM → PNG.
- `font_ocr.py`, `font_map.py`, `sheets.py`, `fill_unknown.py`, `font_review.py`, `queue_review.py` – glyph labelling.
- `extract_text.py` – dumps the script.
- `ppsspp_dbg.py`, `ctl.py`, `trace_*.py`, `mipsdis.py` – PPSSPP remote-debugger helpers / MIPS disassembly
  (needs `RemoteDebuggerOnStartup = True`, `RemoteISOPort = 45699` in ppsspp.ini; restored to off).

## Media
- Videos: `raw/Mov/musical05.pmf`, `musical09.pmf` (sung scenes), `staffl.pmf`, `staffl2.pmf` (credits).
- Music: `raw/Bgm/*.at3` (B = BGM, M01–M15 = musical numbers). Song titles are in `Bgm2.p` / `mu.p`.
- In-game sung lines (e.g. the opening song's first line) are drawn as on-screen captions.

## Status (2026-12-13)
Build everything with `sh build_all.sh` (add `video` to also re-render the two musical movies).
Output: `build/Antiphona_EN.iso`. The original ISO is never modified.

### Pipeline
1. `insert.py` – script text (tl/tm_*.json, jp->en; later files override, `tl/tm_zfit.json` = shortened
   lines that fit their boxes). Overflow report: `build/overflow.json`; `tools/fit.py N|save FILE` helps shorten.
   Font: Liberation Sans Narrow Bold 16, no extra tracking (`en_font.py`). Dialogue box = 2 lines x ~290 px.
2. `prologue.py` – Open.p storybook pages (DXT5 images) redrawn in English.
3. `lyrics.py` – in-game lyric caption sheets (512x512 DXT5/4bpp/8bpp in d_ event files), keyed by md5 of
   the original picture; rows are 24 px, centred at x=240.
4. `imgtext.py` – Title.p menu labels, go.p (game over), inst.p (install).
5. Movies: `pmf_caps.py` (find caption timing/fades in the bottom bar, rows 248-271) -> English in
   `tl/musicalNN_caps.json` -> `pmf_sub.py` (redraw bar, x264 Main@2.1, ref 1, no B, keyint 59, AUD + HRD SEI)
   -> `pmf_mux.py` (re-packs video into 2048-byte PS packs, keeps ATRAC audio packs, fixes header size)
   -> `build/media/Mov/`. `pmf_check.py` validates SCR/PTS. Round-trip of the original ES is bit-exact on decode.
6. `logo.py` (English title logo), `imgtext.py` (also swaps the logo picture in Title.p/TDemo.p and stamps the
   version on the title background), `icon.py` (ICON0), `icon1.py` (ICON1.PMF), `sfo.py` (PARAM.SFO title).
7. `build_iso.py` – writes build/files + build/media into VOL1.DAT (in place, or appended when larger) and
   build/sys/* over PSP_GAME/* (in place).
8. `mkpatch.py make|apply` – VCDIFF (.xdelta) patch writer/reader.
Series terminology follows the official Rhapsody (Marl Kingdom) localization; see tl/glossary.md.
A full review pass is in tl/review/ (fixes applied via tl/tm_zreview.json).

### Gotchas
- **VOL1.odi has duplicate names** (27 non-voice files, e.g. d_/d0900.p, listed twice with identical data).
  The game uses the *first* entry; build_iso now patches every entry with the same name.
- Japanese button layout: circle = confirm, cross = cancel.
- GIM: multi-picture files use palette k for picture k; fmt 10 = DXT5 (PSP block order).
- pack: tolerant parser handles offset-0 empty entries + padding word (mu.p, Bgm2.p, m_099.p).

## Not done
- Staff-roll movies (staffl/staffl2.pmf, same picture; staffl2 is 2 frames longer): the credits scroll up at
  exactly 1.3587 px/frame (offset round(V*f)) over a static parchment at screen x>=200. `staff_roll.py` stacks
  aligned frames into one 10330-px roll and splits it into 344 text pieces; `staff_en.py` erases them (static
  background + blurred per-frame correction, mask limited to the text boxes) and draws the English roll,
  scaled by each frame's measured text contrast so fades still work. Text: tl/video/staff_credits.json.
  Unverified name readings: 宮川香月, 藤田圭宣, 中渡佑, 小島誉士, 堀清香, 島田越湖, 明永敏悟, 近藤誉子.
- Title logo (Japanese artwork) left as is.
- Musical movies not yet seen in-game (they are only reachable late in the story / Musicals menu).
