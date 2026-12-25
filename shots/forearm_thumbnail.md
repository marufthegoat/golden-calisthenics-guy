# Shot: "Your forearms will never grow" thumbnail

Final approved version: **`renders/thumbnails/Thumbnail_v23.png`** (white "won't" / "grow.", both behind him, dark blue background, 65px from each edge).

## Rebuild from the saved passes (no Blender needed, exact)

```bash
cd pipeline
FLINES=0 FX=695 FY=330 python3 compose3.py ../renders/base/d_sw.png Thumbnail_v23.png \
    470 3200 0 3200 0.40 -120 -15 192 74 248 -78 248
```

This reproduces v23 pixel-for-pixel; it was tested from this repo. It also writes `Thumbnail_v23_phone.png`, a small preview of how the thumbnail reads on a phone feed.

Arguments: `src out  y0 y1 x0 x1  scale  px py  S  tx1 ty1  tx2 ty2`
- `y0 y1 x0 x1`: crop of the 3200px render
- `scale`: resize factor for the crop; `px py`: where the character lands on the 1280×720 canvas
- `S`: text size; `tx1 ty1`: "won't" position; `tx2 ty2`: "grow." position (negative x right-aligns it)

Text options (environment variables):
| Var | Effect |
|---|---|
| `OLW` | outline width of both words (default 0.14 × size) |
| `OLW2` | outline width of "grow." only |
| `GROWCOL=r,g,b` | fill colour of "grow." (0–1 floats). Red version: `0.93,0.12,0.12` |
| `FRONT2=1` | "grow." drawn in front of the character |
| `TEXTFRONT=1` | both words in front |
| `FLINES` | strength of the background focus lines (0 = off, the approved look) |
| `FX FY` | centre of the background glow |
| `RGLOW` | red glow around the character (rejected) |

Other versions as built:
- v29 (new styled font: italic Anton, thicker outline, hard navy drop shadow, subtle white-to-blue gradient, auto-symmetric margins):
  `SHX=0 SHY=15 SHA=1 SHC=0.02,0.06,0.16 GRAD=0.78,0.85,0.95 OLW=0.17 FONT=Anton SLANT=0.10 FITW=432 FLINES=0 FX=695 FY=330 MARGIN=60 XOFF=7 python3 compose3.py ../renders/base/d_sw.png Thumbnail_v29.png 470 3200 0 3200 0.40 -120 -15 192 74 240 -78 240`
- v30 (v29 text on a greyish charcoal background; `BG=charcoal`, default `BG=blue`):
  `BG=charcoal SHX=0 SHY=15 SHA=1 SHC=0.05,0.05,0.06 GRAD=0.80,0.80,0.82 OLW=0.17 FONT=Anton SLANT=0.10 FITW=432 FLINES=0 FX=695 FY=330 MARGIN=60 XOFF=6 python3 compose3.py ../renders/base/d_sw.png Thumbnail_v30.png 470 3200 0 3200 0.40 -120 -15 192 74 240 -78 240`
- v31 (slightly darker charcoal): same as v30 with `BG=charcoal_dark`
- v32 (darker charcoal): same as v30 with `BG=charcoal_darker SHC=0.03,0.03,0.035`
- v33 (human anime skin tone, One Punch Man style, darker charcoal): recolour the finished render, then compose with the original's cut-out shape:
  `python3 skinswap.py ../renders/base/d_sw.png d_sw_skin.png ../renders/base/dg_final.png ../renders/base/d_cut.png`
  `ALPHASRC=../renders/base/d_sw.png BG=charcoal_darker SHX=0 SHY=15 SHA=1 SHC=0.03,0.03,0.035 GRAD=0.80,0.80,0.82 OLW=0.17 FONT=Anton SLANT=0.10 FITW=432 FLINES=0 FX=695 FY=330 MARGIN=60 XOFF=6 python3 compose3.py d_sw_skin.png Thumbnail_v33.png 470 3200 0 3200 0.40 -120 -15 192 74 240 -78 240`
  (`ALPHASRC` is needed because the brightest skin highlights are close to the render's background colour.)
- v42 (reverted by the user; v41 is current): new closer camera + realistic relight. Run from `pipeline/`:
  1. `bash build42.sh` renders the toon/ID passes and saves the posed scenes `eg.blend` (skin) and `er.blend` (dissected forearm). Camera: az 103, el 8, lens 20, rad 0.283, off (0.15,-0.31,-0.215). `scout.sh "{'A':dict(...)}"` previews many cameras in one go.
  2. `CL=0.0034 python3 real.py eg.blend R_eg.png 1920 1080 48` and `SWEAT=0 python3 real.py er.blend R_er.png 1920 1080 48` (about 5 min each on 2 cores): Cycles, physically based skin/muscle, fused skin, veins from `veins.json` (paths in a 960x540 frame), 3D sweat beads. The saved `R_er.png` predates the last small lighting changes.
  3. Make a blank source and the background + text with `layout.py` (`"bg":"blue"`, v41 text settings) as `/tmp/bgtext.png`, then `python3 compose_real.py base42.png` (run next to the R_*, er_* files in `renders/base/`).
  4. `LFS=62 python3 tagarrow.py base42.png Thumbnail_v42.png 244 651 "20 MUSCLES" 391 634 570 700 742 626`
- **v49 (awaiting approval):** the original's painted shading and line widths on the clean drawing. `build49.sh` rebuilds it.
- **v48:** v47 with fewer, larger, crisper shadow planes. `build48.sh` rebuilds it.
- **v47 (the mix the user picked):** mix of v45 and v46. Both shadings become light levels (0 deep .. 4 rim), are averaged (`WO` = weight of the old one, default .48) and cut into crisp tones again; old hair and muscle render, v45's rim and black creases. `build47.sh` rebuilds it.
- **v46:** the original painted gold shading, hair and muscle render (`dg`, `dr_E`) under the new clean lines, no sweat. `build46.sh` rebuilds it.
- **v45 (flat angular gold shading; user preferred the old shading):** the old yellow character (v41) with all lines redrawn, no sweat. Same drawing as v44 with `GOLD=1` (gold palette, light planes `GLOW`, heavier outline on the shadow side); `build45.sh` rebuilds it.
- **v44 (peach version):** v43 with only the skin shading rebuilt: darker core shadows, sparse black wedges, flat rim highlight. `planes44.py` holds every plane as a hand-placed polygon; `build44.sh` rebuilds it. Lines, cutaway, hair, props and text are pixel-identical to v43. Watch the jaw: a black wedge on the face side reads as a grinning mouth, so keep it on the neck side.
- **v43:** v41's exact pose, camera and layout, redrawn as clean vectors in peach-tan with no sweat. Run next to v41's files:
  1. `MARKS=1 python3 redraw41.py c1m.png c1a.png` (outline traced from the `dg_id` mask, muscle lines and shadow planes hand-placed, forearm from `dr_E`; prints the overlap with the original outline: 0.995 without `MARKS`)
  2. `layout.py` / `tagarrow.py` with v41's settings, `src` = c1m.png, `alpha` = c1a.png.
  The user prefers this old pose and silhouette over the v7/v8 model for the thumbnail.
- **v41 (current):** v40 on the original blue background** (layout.py `"bg":"blue","shc":"0.02,0.06,0.16","grad":"0.78,0.85,0.95"`). Blue is the complement of gold.
- v40: the gold strain version (anger mark + shaking hands, as in v22) in the v39 layout.** Gold `d_sw.png` → `props_steel.py` → the two `notchfix.py` passes → `strain.py dg in out 2005 880 58` → `redpop.py` 1.18 → `layout.py` / `tagarrow.py` with v39's settings. The cut-out shape must include the shake marks, which sit outside the body (alpha source `d_sw_gnb_s.png`).
- v39: full layout redesign. "won't / grow." stacked big on the left, character about 20% bigger on the right (scale 0.47), the bubble replaced by a red "20 MUSCLES" tag plus a bold white arrow to the cut-open forearm, and the red muscles made about 18% brighter. Built from v37's `d_sw_skin_n2.png`:
  ```
  python3 redpop.py d_sw_skin_n2.png d_sw_skin_rp.png ../renders/base/win_mask.png 1.18 1.0
  python3 layout.py '{"src":"d_sw_skin_rp.png","s":0.47,"head":[892,170],"fitw":412,"ty":218,"margin":67,"fx":920,"fy":365,"env":{"STACK":1,"LINEH":0.93}}' base39.png
  LFS=62 python3 tagarrow.py base39.png Thumbnail_v39.png 244 651 "20 MUSCLES" 391 634 620 718 845 640
  ```
  `layout.py` takes a scale and the thumbnail position of the head, then runs compose3 (plus zoom2 if a `bubble` is given). `compose3` `STACK=1` stacks the two words left-aligned (`LINEH` = line spacing). `tagarrow.py in out tagx tagy LABEL ax ay cx cy tx ty` draws the tag and a curved arrow from (ax,ay) via (cx,cy) to (tx,ty).
  Layouts tried and rejected on the way: bigger character with the bubble on the left (hides the gripping hands, so the wrist curl stops reading); bubble on the right (covers the V-taper, messy); scale 0.52 (near forearm runs off the bottom); a small bubble (unreadable); split text with tag and arrow (hair still covers letters).
- v38 (reverted by the user; v37 is current): v37 with the boxy zig-zag line on the front of the shoulder muscle redrawn as one smooth curve. After v37's `rimfix.py`:
  ```
  python3 redrawline.py d_sw_skin_n2.png d_sw_skin_r.png 2102 1253 2203 1428 2152 1252 2106 1266 2106 1392 2152 1430 7.5 2100,1410,2132,1428
  ```
  plus a short 7 px connector from the little loop (2090,1298) to the curve (2121,1302). Then compose3 (`ALPHASRC=d_sw_nb.png`) + zoom2 as v37, using `d_sw_skin_r.png`. `redrawline.py` erases the ink in a box (minus exclusion boxes), inpaints the skin, and draws a cubic curve (P0..P3, width) in its place.
- **v37: v36 with the boxy notch on the left of the shoulder smoothed** into one curve from neck to delt (and the squiggle beside it removed). After v36's `strayfix.py`:
  ```
  python3 notchfix.py d_sw_skin_fix.png ../renders/base/d_sw.png d_sw_skin_n.png d_sw_n.png 1810 1260 1990 1400 32
  python3 notchfix.py d_sw_skin_n.png d_sw_n.png d_sw_skin_nb.png d_sw_nb.png 1820 1290 1915 1375 42
  python3 rimfix.py d_sw_skin_nb.png d_sw_nb.png ../renders/base/dg d_sw_skin_n2.png 12 48 0.8
  ```
  then compose3 (`ALPHASRC=d_sw_nb.png`) + zoom2 as v36, using `d_sw_skin_n2.png`. `notchfix.py` closes the silhouette inside a box (x0 y0 x1 y1, radius r) and writes a matching alpha source; too big a radius creates new spikes, so use small boxes.
- v36: v35 with fixed body lines.** After `props_steel.py`, run:
  ```
  python3 closelines.py d_sw_skin_p.png ../renders/base/d_sw.png ../renders/base/dg d_sw_skin_pc.png 70      # extend loose line ends to the next line/edge
  python3 rimfix.py d_sw_skin_pc.png ../renders/base/d_sw.png ../renders/base/dg d_sw_skin_pcr.png 12 48 0.8  # even outer outline + blend the white rim band
  YMAX=1650 python3 strayfix.py d_sw_skin_pcr.png ../renders/base/d_sw.png ../renders/base/dg d_sw_skin_fix.png 2500  # drop floating dashes (upper body only)
  ```
  then compose3 + zoom2 exactly as v35, using `d_sw_skin_fix.png`.
- v35: v34 in the teal colour scheme.** Same commands as v34, with compose3 using `BG=teal SHC=0.0,0.10,0.13 GRAD=0.72,0.90,0.95` and zoom2 using `ZBG=70,52,14`. Other palettes available: `navyteal`, `purple`, `emerald` (compared in `renders/delivered/Color_schemes.png`).
- v34: skin tone + steel-grey props + "20 MUSCLES" zoom bubble**, character nudged right (px -95) so the bubble clears his hands:
  ```
  python3 skinswap.py ../renders/base/d_sw.png d_sw_skin.png ../renders/base/dg_final.png ../renders/base/d_cut.png
  python3 props_steel.py d_sw_skin.png ../renders/base/dg d_sw_skin_p.png
  ALPHASRC=../renders/base/d_sw.png BG=charcoal_darker SHX=0 SHY=15 SHA=1 SHC=0.03,0.03,0.035 GRAD=0.80,0.80,0.82 OLW=0.17 FONT=Anton SLANT=0.10 FITW=432 FLINES=0 FX=720 FY=330 MARGIN=60 XOFF=6 python3 compose3.py d_sw_skin_p.png base34.png 470 3200 0 3200 0.40 -95 -15 192 74 240 -78 240
  MASK=../renders/base/win_mask_tight.png LFS=56 WEDGE=0.20 ZBG=66,64,62 python3 zoom2.py base34.png d_sw_skin_p.png ../renders/base/d_sw.png Thumbnail_v34.png 224 492 146 1595 1680 205 535 470 "20 MUSCLES"
  ```
  `zoom2.py thumb render alpha_src out  cx cy R  sx sy sr  tx ty  LABEL`: bubble centre/radius on the thumbnail, source centre/radius in the 3200px render, pointer target. `MASK` isolates the anatomy (cutaway window) on a dark background.
  New options: `FONT` (any installed font), `SLANT` (italic shear), `FITW` (scale text so "won't" is this many px wide), `MARGIN` (auto-place both words this far from the edges), `XOFF` (nudge both words; slant shifts them), `SHX/SHY/SHA/SHC` (shadow offset, opacity, colour), `GRAD` (bottom colour of the text gradient).
- v28 (red, thick-outlined "grow." in front): `FRONT2=1 OLW=0.14 OLW2=0.26 GROWCOL=0.93,0.12,0.12 FLINES=0 FX=695 FY=330 python3 compose3.py ../renders/base/d_sw.png Thumbnail_v28.png 470 3200 0 3200 0.40 -120 -15 192 69 248 -84 248`
- After changing outline widths, re-measure the margins: the outer edge of the black outline should be the same distance from both sides.

```python
import cv2,numpy as np
a=cv2.imread('Thumbnail_v23.png').astype(int)[60:290]
xs=np.where((a.sum(2)<45).any(0))[0]; print('left',xs.min(),'right',1279-xs.max())
```

## Full chain from scratch

1. **Gold pass** (`dg`): pose `KW3` (kneeling reverse wrist curl, looking steeply down) at 3200px with `pose_hi.sh`, `goldfore.env` and `FOREPAL` loaded. Camera:
   ```
   CAMC={'az':80,'el':10,'lens':20,'tgt':'HeadMerged','rad':0.50,'off':(0.25,-0.17,-0.26)}
   EYES=dict(z=1.578,x=0.035,w=0.042,h=0.0082,tilt=22,pt=0.25,skew=0.55,brow=0.9,lower=0.5,pb=1.6)
   ```
   Use crease mode `none` for this shot (the abs centreline crease draws stray triangles across the arm).
2. **Anatomy pass** (`dr`): same pose and camera with the `FOREARM` palette and `anat=1`: red muscles, blue-grey tendons, ivory wrist bones. Uses `HANDS3D cut=9, hidemed=9` so the hand bones are not removed.
3. **Fibers**: `REDONLY=1 python3 fibers.py dr dr_final.png dr_E.png` adds muscle-fibre streaks to the red parts. (Approximate: the saved `renders/base/dr_E.png` used slightly different settings.)
4. **Cutaway**: `WINBASE=dr python3 cutaway.py dr_E.png dg_final.png d_cut.png` shows the red forearm through a window in the gold skin, with a skin lip edge. (The exact `MG/AMP/BW` values used for the saved `d_cut.png` weren't recorded; the defaults come out about 99% the same.)
5. **Sweat**: `python3 sweat.py dg d_cut.png d_sw.png`. Exact.
6. **Compose**: the command above.

Render one Blender pass at a time: four in parallel ran out of memory.
