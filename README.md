# Songstress of Antiphona ~The Angel's Score Op.A~ — English translation (v1.7)

Fan translation of **Antiphona no Seikahime ~Tenshi no Gakufu Op.A~** (アンティフォナの聖歌姫 ～天使の楽譜 Op.A～),
Nippon Ichi Software / O-TWO, PSP, 2009 (ULJS00229, disc version 1.01).

## What's translated
- All script text: story, NPCs, menus, items, skills, help and system messages, the Observation Notes, song titles.
  Faithful first, then localized. Character voices and verbal tics are kept, and Marl Kingdom series names follow
  the official NIS America / Atlus Rhapsody localization (Marjoly, Myao, Nyanko, Kururu, Crea, Inotium...).
- Image text: the title logo, title menu, opening storybook prologue, Game Over, install screens, the chapter
  title cards, world-map place names and prompts (Zoom In / Hide), and the menu and battle UI labels.
- In-game song lyrics (caption sheets) for every musical number.
- The two musical movies: the burned-in Japanese lyrics are replaced with English subtitles.
- The staff-roll movies: the scrolling credits are redrawn in English (roles, cast with official character
  names, romanized staff names, song titles, companies).
- EBOOT strings: chapter and place names shown on the save/load screen.
- System files: save-data banners, icon (ICON0), animated icon (ICON1), and the game title shown in PPSSPP / the XMB.
- A version number in the lower right of the title screen and in the title (`English v1.7`).

### Changes in v1.7
- "Doll" is now "puppet", matching the official Rhapsody localizations: story, menus, Observation Notes, the monster
  type, the special puppets Lento summons, the credits, the first chapter title and its save-screen name. Actual toys
  and appliances (Laundry Doll Drumbeat, Limited Father Doll) are still dolls.
- The special puppet Tuttius had two spellings (menus said "Tsutias"); it now matches the credits.

### Changes in v1.6
More fixes from HippyJ3's playtesting on RetroGameTalk:
- Help-bar descriptions are no longer cut off. The bar only shows about 62 characters, so every longer one was shortened:
  items, accessories, key items, shops, training, dolls, Melody Cards, quest board and book genres. The build now
  flags any that are too long.
- Accessory names, doll song names and Melody Card targets no longer run into the number or column beside them (the
  "... Encyclopedia" accessories are now "... Guide", and so on).
- All party and doll names are drawn at the same size (Pachika and Segno were smaller).
- Missing spaces fixed: "Miabel is in a Haze!", "26 EXP gained!", "above ground", "Majori Girls".
- Profile lines that ran out of their box were shortened.
- The save-data and install-data banners are now in English, and save titles fit the PSP's save screen.

### Changes in v1.5
- Skill descriptions no longer run past the edge of their box on the status page.
- Two different items were both called "Night Sun"; the quest gem from the Forest of Darkness is now "Sun of Night".
- Item names in pickup, trade and quest messages now match the item list (Limited Father Doll, Fan Club Card,
  Plesiosaurus Tear, Slow Simmer, Special Doll: Ropey).
- "Blessing (Spring)" and the other three seasons are now "Spring Blessing Mark" etc., matching the "Mark of
  Blessing" in the story.
- One song title was shortened to fit its list.

### Changes in v1.4
Fixes from player feedback on RetroGameTalk (thanks, HippyJ3):
- Every line now fits its box: item and skill descriptions in the help bar, equipment and item names,
  the Words list, character profiles, quest board requests and Royal Capital NPC dialogue (190 lines shortened).
  Long item names were shortened everywhere they appear (e.g. "Limited Father Doll", "Kingdom of Antiphona").
- Fixed missing spaces where two-line descriptions are joined in the help bar ("recoverfrom", "toenemies").
- "EXP gained!" now has a space after the number; the bottom bar and results header read "EXP Gained".
- Profile labels (Name, Race, Home, Likes, Dislikes) are one size, left-aligned and no longer clipped;
  "Usable By" and other menu labels are no longer cut off.
- Fixed a Humming Hill line that didn't match its voice clip ("Big sis Miabel! Guess what, guess what!").

### Changes in v1.3
- Fixed dialogue that ran past the bottom of the text box (18 lines; most were in Humming Hill).
- Fixed the save-list entry for the install data, which was still in Japanese.

### Changes in v1.2
- Chapter cards, map place names, map prompts, UI labels and save-screen names are now in English.
- Whole-script pass so dialogue reads like natural spoken English (meaning unchanged).

Staff names are romanized from kanji; a few readings could not be confirmed and may be off.

## Applying the patch
Download `Antiphona_EN_v1.7.xdelta` from the Releases page. You need this exact original dump:

| | |
|---|---|
| File | `Antiphona no Seikahime - Tenshi no Score Op.A (Japan) (v1.01).iso` |
| Size | 767,885,312 bytes |
| MD5 | `e05d81929037158ae5dc291d37a4cece` |

Then apply it with any xdelta (VCDIFF) patcher, e.g. Delta Patcher, or:

    xdelta3 -d -s "original.iso" Antiphona_EN_v1.7.xdelta Antiphona_EN.iso

or with the bundled pure-Python applier (no dependencies):

    python tools/mkpatch.py apply "original.iso" Antiphona_EN_v1.7.xdelta Antiphona_EN.iso

Result: 789,370,880 bytes, MD5 `3ae3825d5d2178ba44ed8cf216b5d1a7`.

### Compressed images (CSO / ZSO)
xdelta patchers need the plain ISO, but the bundled applier also reads a compressed original (`.cso` or `.zso`,
as made by maxcso, UMDGen, CisoPlus and similar) and can write the result as CSO:

    python tools/mkpatch.py apply "original.cso" Antiphona_EN_v1.7.xdelta Antiphona_EN.iso
    python tools/mkpatch.py apply "original.cso" Antiphona_EN_v1.7.xdelta Antiphona_EN.cso
    python tools/mkpatch.py apply "original.iso" Antiphona_EN_v1.7.xdelta Antiphona_EN.cso

The compressed original must hold the same dump as above (the MD5 is of the uncompressed ISO). Output ending in
`.cso` is a standard CSO v1 file that PPSSPP and PSP custom firmware load. `tools/cso.py` converts on its own:
`python tools/cso.py decompress IN.cso OUT.iso` / `python tools/cso.py compress IN.iso OUT.cso`.
Both tools need only Python 3 (no extra packages); `mkpatch.py` and `cso.py` must sit in the same folder.

Tested in PPSSPP 1.19.2 and 2.0. Real hardware has not been tested.

## Special thanks
- **HippyJ3** for playtesting and the detailed, screenshot-annotated bug reports behind v1.4 and v1.6.

## Building from source
See `NOTES.md` for the formats and the full pipeline. In short: extract the ISO to `iso/`, unpack `VOL1.DAT` with
`tools/odi_extract.py` into `raw/`, decompress to `dec/`, then run `sh build_all.sh` (`sh build_all.sh video`
re-renders the musical movies). Translations live in `tl/` (`tm_*.json` map a hash of each Japanese line, see `tools/jkey.py`, to English;
later files override earlier ones: `tm_znat.json` = natural-English pass, `tm_zreview.json` = review fixes,
`tm_zzfit.json` = lines shortened to fit, `tm_zzzaudit.json` = v1.5 audit fixes, `tm_zzzv16.json` = v1.6 fixes, `tm_zzzv17.json` = v1.7 puppet terminology). The Japanese text comes from your own dump (`tools/dump_script.py`). The version number is in
`tools/version.py`. `tools/mkpatch.py make` creates the patch.

This repository contains no game data; you need your own copy of the game.
