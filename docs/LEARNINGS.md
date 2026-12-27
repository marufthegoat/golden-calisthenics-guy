# Everything learned

## 1. Channel research (December 2026)

Data: 162 recent videos from 7 cartoon fitness channels (Yellow Dude, Captain Workout, Bro Pump, Gorilla Bum, Decoded Fit, LazyGains, Mr. Leo), collected from public YouTube pages on Dec 17, 2026. Each video is scored against its own channel's median views (1× = typical, hit = 3×+, flop = 0.5× or less). Uploads under two weeks old are left out. Full data and scripts: `research/` (`an.py` prints every table below; `report.html` is the full report page).

**Which ideas work (median score):**

| Idea | Videos | Median | Hits |
|---|---|---|---|
| Test yourself ("How weak are you for your age?") | 4 | **19×** | 3 |
| Gym vs home | 3 | 7.1× | 2 |
| Fighting | 5 | 5.0× | 4 |
| You're doing it wrong | 12 | 2.3× | 4 |
| Daily habit / challenge | 17 | 2.1× | 7 |
| How your body works | 8 | 1.5× | 2 |
| Fat loss | 25 | 1.1× | 9 |
| Muscle / body part | 26 | 0.74× | 3 (11 flops) |
| Skill / first rep | 17 | 0.69× | 1 |
| Food / diet | 8 | 0.40× | 0 |
| Motivation / lifestyle | 4 | 0.28× | 0 |

Ideas with fewer than 5 videos are small samples: treat them as hints.

**Title patterns (hit rate vs the rest):**
- "wrong / stop / mistake": median 2.2× vs 1.0×
- "what happens / what it does": 2.0× vs 0.96×
- "lazy / boring / easy": 1.7× vs 0.99×
- "secret / truth / real": 40% hits vs 24%
- "belly fat": 50% hits vs 22%
- "how to" (0.77×) and "why" (0.61×) underperform
- Short titles (6 words or fewer): median 2.0× vs about 1×
- Random ALL-CAPS words hurt: 14% hits vs 26%

**Thumbnails:**
- Split images (two states side by side, before/after): hit 3× or more **35% of the time (13 of 37) vs 12% (3 of 25)** for single images, on Captain Workout, Bro Pump and Gorilla Bum. On Bro Pump: 2.2× vs 0.19×.
- Seen on hits: two bodies with one change, in the same pose; red for bad and green for good placed on the muscle; a zoomed circle showing inside the body; one to three huge words; **the same character every time** on a plain background.
- Seen on flops: objects as the subject (food, pills); generic text ("5 HABITS"); two sides that look almost the same; a new look every upload; jokes that need explaining.

**Small channels:**
- They break out with ideas about the viewer's own body ("Your calf shape reveals…", 272K views on a channel that usually gets 2K) and with a checkable answer or one clear villain.
- Copying a crowded idea fails. Captain Workout's "20 Push-Ups Every Day" got 1.6M; 14 newer copies from small channels topped out at 17K, and half had 132 views or fewer.
- Repeating your own hit formula decays fast: Mr. Leo's insulin video got 982K, then cortisol 25K, metabolism 4K, visceral fat 1.9K, leptin 909.
- Decoded Fit uses big-channel titles but has no recurring character: one 1.3M fluke, the rest tiny. That's the likely reason, not a proven one.

Caveat: click-through and watch time are private, so this shows what went with views, not what caused them.

## 2. Character decisions

- **Dec 22 2026: model v5 (new base sheet, `renders/delivered/Model_v5_turnaround.png`).** Peach/tan skin instead of gold, matte two-tone cel shading, few bold tapered lines, wider waist, rebuilt hands/feet/hair/shorts, relaxed stance. Run from `pipeline/` (copy `model/v5/base_relax.blend` next to it):
  `EL=0.221,0.030,1.120 WR=0.270,-0.046,0.952 python3 cel5_scene.py base_relax.blend /tmp/v5 && bash sheet5.sh`
  `cel5_scene.py` fuses all anatomy pieces into one skin and builds the hands, feet, shorts and hair (`locks.py`); `cel5_draw.py` does the shading and lines (`features.py` = hand-placed lines per view). EL/WR = left elbow and wrist position.
  Why the old look was scratchy: lines were traced from the borders of 600+ separate anatomy meshes. Fusing the skin and placing lines by hand fixes it.
  **Locked Dec 22 2026** after a fix pass: sloped traps, bigger hands and eyes, feet turned in, slimmer ankles, contour-smoothed shadow edges, real ear, tight nape hair. `python3 layout5.py` builds the labelled sheet.
  **Grip test** (`renders/delivered/Grip_test_wrist_curl_v5.png`): `python3 rest5.py && bash pose5.sh && python3 cel5_pose_draw.py /tmp/v5 pose_v5.png` (set `RS=2560,1440`; needs `eg.blend`, `er.blend`, `base_stand.blend` from `model/v5/`). `cel5_pose.py` builds each finger along an arc at bar radius + finger radius, so it cannot clip the bar. `cutaway5.py` draws the forearm muscles as a designed illustration mapped into the window; tracing the real anatomy meshes gave voids and crack-like lines.
  Limits: muscle lines (`features_pose.py`) and the ear position are placed by hand for this one camera, so every new pose or angle needs its own. The thumbnail (v41) still uses the old gold model.

- **Dec 21 2026: switched from gold to a human anime skin tone (One Punch Man style).** Flat peach cel shading: `skin.env` (palette `S5 = #a3604c / #da9676 / #f6c6a3 / #ffe2c9`, rim `#ffe6d2`) for new renders; `skinswap.py` converts existing gold renders by mapping each pixel along the gold shading ramp to the same spot on the skin ramp (keeps the anatomy cutaway, hair, shorts, props and background untouched).
- Recolour gotchas found: a loose colour mask also catches dark grey props, the hair and the plain render background; gold antialiasing around the cutaway window and in the refracting sweat drops needs including; and very light skin highlights get keyed out as background unless the cut-out comes from the original render (`ALPHASRC`).

- Started as an all-black shadow figure, with a gray "before" and gold "after" version. **Final decision: gold only**; the gray version is scrapped.
- Gold, bulky calisthenics build: bigger chest, visible obliques, strong V-taper, black spiky anime hair, white eyes, black shorts.
- Shading must look **cartoonish, not realistic**: 3 flat tones of gold plus a highlight (`G5`), then `tonefix`.
- Hands stay at the original size (`ARMX` scale 1.0); scaled-up hands looked blocky.
- Muscle outlines matter: separate line groups for the left and right pec, quads, biceps/brachialis.

## 3. Modelling lessons (what broke and the fix)

| Problem | Cause | Fix |
|---|---|---|
| Chest looked like one slab | both pecs drawn as one line group | split the pecL/pecR groups, `PECNOAB` |
| "Gap" under the chest | abdominal part of the pec | `PECNOAB=1` |
| Chest looked "flared out" | pec sculpting pushed it forward | removed the sculpt, used `PECF=2.0` inflation only |
| Sunken stomach in side view | chest/back mass too big vs the abs | `SHEATHF=1.6` (thicken the rectus sheath), less `PEC` |
| No visible obliques | the oblique mesh is a thin sheet | `OBLF` + `OBLX` inflate only its side part; split off the front sheet (`OBLSPLIT`) |
| Extra ab lines appeared | removing the rectus sheath | keep the sheath; split the oblique instead |
| Lost V-taper after bulking | waist grew with everything | strengthen the `PROP` waist pinch and lats |
| Forearms grew with the bulk | global inflation | `FAFIX` |
| Fins sticking out of the back | thoracolumbar fascia at high inflation | hide it (`HIDEP`) |
| Butt through the shorts in a squat | cloth not skinned | shorts copy the nearest body vertex weights (cKDTree) |
| Forearm twisted like a candy wrapper | all pronation at the wrist | `_twist()` spreads it along the forearm; 110° twist + 70° wrist roll |
| Hand went through the bar | fixed fist curl | contact-based grip: each finger joint bends until it touches the bar |
| Arms swung backwards when kneeling | the torso lean wasn't compensated | upper arm about -74° when the spine leans 34° |
| Hand bones vanished in the anatomy pass | cut / hide thresholds | `HANDS3D cut=9, hidemed=9` for that pass |
| Stray triangle lines across the arm | the abs centreline crease | crease mode `none` for that shot |
| Out of memory | four Blender renders in parallel | render one at a time |

## 4. Thumbnail lessons (first video)

Video: **"Your forearms will never grow"**, deliberately a little clickbaity. The content delivers: the forearm has many muscles, so one exercise isn't enough, and the video shows the exercises that actually grow it.

- Final: `renders/thumbnails/Thumbnail_v23.png`. Character in the middle doing a kneeling reverse wrist curl, the forearm cut open to show red muscles, tendons and wrist bones; looking down, sweating, serious ("trying his hardest but it still won't grow"); big white **won't** on the left and **grow.** on the right (lowercase, with a full stop); dark blue background with no focus lines; text the same distance from both edges.
- Tried and rejected by the user (kept in `renders/thumbnails/` for reference):
  - v18: huge staggered words
  - v22: strain veins and shake lines
  - v24: red glow around him
  - v25 to v28: red "grow.", thicker outlines, words in front of him (went back to v23)
- Light-blue background was replaced by dark blue (the `compose3_light.py` backup keeps the light version).
- Realistic sweat: glossy streaks running down the face, neck and shoulders, and clear refracting drops (no outlines).
- Always check the thumbnail at phone size (`*_phone.png`).
- v42 realism: veins as tube meshes looked like cracks; a blurred height map projected from the camera into the skin's bump looks like real veins. Voxel-remeshing all muscle plates into one skin (grow, remesh, shrink, smooth) removes seams and the neck gap; carve the muscle borders back in lightly with the same height map. Muscle fibres: noise stretched along each muscle's own long axis. Glass sweat renders as dark moles; glossy skin-coloured beads read as sweat. Moving the camera slightly behind the side view (az 103) clears the near weight plate off the forearm.
- v39 layout: text on the left, subject on the right. Stacking "won't / grow." in the left column frees the head from the gap between the words, so the character can be bigger (the head-to-forearm height limits the scale to about 0.47). A label plus an arrow pointing at the in-place cutaway beats a zoom bubble once the forearm is big enough, and it keeps the hands and bar visible. Watch tangents (the period of "grow." touching the plate) and line all left-column elements up on one margin.
- v36 line fix: the lines "didn't connect to the body" at the shoulders because the outer outline was thin (1–5 px) with a near-white rim-light band right inside it, which read as a gap. Fix: an even 12 px outer outline (at 3200 px) plus blending the rim band into the light skin tone. Gotchas: sweat highlights match the render background, so fill holes in the silhouette first (or the sweat turns black); falling drops must be skipped; don't delete floating lines low on the body, as one of them defines the obliques.
- v35 colour scheme: teal background. Teal is the complement of skin and red, so the character and the anatomy pop hardest. Compared against charcoal, navy-teal, purple (dulls the skin), emerald (red/green reads as Christmas and is bad for colour-blind viewers) and teal with a yellow "grow." (kept as a possible A/B test).
- v34 upgrade: a zoom bubble showing the isolated forearm anatomy with a red "20 MUSCLES" tag (previews the video's point: the forearm is about 20 muscles, so one exercise isn't enough), steel-grey plate/bench so the props don't vanish into the dark background, and the character nudged right so "won't" is no longer hidden by the hair. Zooming too far shows an unreadable red blob; show the whole forearm from tendons to elbow, cut out on a dark background, and keep the pointer thin so it doesn't clutter the hands.

## 5. Ideas noted but not made yet

- Script and voiceover for "Your forearms will never grow".
- An earlier candidate: a grip-strength video ("what your grip says about how strong you really are") with a handshake-test thumbnail.
- Based on the research: test-yourself and "you're doing it wrong" formats, split before/after thumbnails, and the same gold character in every thumbnail.

## v6: inking and line-craft pass (2D only, model unchanged)
Uses the v5 passes (`/tmp/v5_*.npz`): `bash sheet6.sh && python3 layout6.py && python3 compare6.py`.
- Three fixed weights: outline 19 px, planes and joints 60%, details 35% (`T1` env var scales all three).
- Lines are straights joined by softened corners (simplify, then a light smooth), never Bezier arcs. An end either touches another line at full weight or lifts to 42% with a round tip.
- Ribs, ab ticks and calf ticks are gone; `shadows6.py` holds hand-cut shadow polygons for those forms.
- Hair: tips narrower than about 25 degrees get cut flat by the outline's corner join. Pull the tip in and raise the miter limit.
- Close narrow gaps in the silhouette first, but not at the jaw/neck corner, or the outline balloons.
- A wide shallow jaw curve reads as a smile; use a flat chin with steep sides.

## v7: sharp manga redraw
Run: `python3 cel7_scene.py` (about 2.5 min, needs model_v5.blend, writes `/tmp/v7_*.npz`), then `bash sheet7.sh && python3 layout7.py && python3 compare7.py` (about 15 s).
- The 3D body is unchanged. Hair and shorts are hidden in the render and drawn by hand as polygons (`face7.py`, `lines7.py`).
- Proportions are a 2D stretch in `cel7_draw.py` (`KZ/FZ/SX`): longer legs, slightly smaller head, 6% narrower. A posed render needs the same stretch done in 3D before posing.
- The cartoon look came from rounded hair, skirt-shaped shorts, over-smoothed shadow normals and no blacks, more than from line weight.
- Tones: skin #dcb193, shadow #94665f, spot black #141117. Shadows are cut from less-smoothed normals, with small islands and holes absorbed; blacks are hand-placed in `shade7.py`.
- Outline: thin stroke plus a small offset fill away from the light, so the shadow side is heavier and corners stay sharp.
- Even spikes make hair look like a cog. Several spikes under the jaw read as a goatee; use one plain wedge.
- Face: a jaw as wide as the neck reads as a square block. Narrow the neck (`nw` in cel7_draw.py) and taper cheekbone to chin (`FACE`/`PROF` in face7.py).

## v8: v7 look on a moving 3D body (wrist curl test)
Run in `pipeline/v8`: `hand8.py` -> `build8.py` -> `bind8.py` -> `bash run8.sh $(seq 1 36)` -> `bash film8.sh`. About 12 s per 1080p drawing on 2 cores.
Needs: `../model_v5.blend`; github.com/EL4CTEO/blender-skills (MIT) and the MPFB data folder (github.com/makehumancommunity/mpfb2, assets CC0) cloned under /tmp/dl. Paths are at the top of hand8.py and bind8.py.
- blender-skills used: bind_mesh, rig_check, stress_poses, loop_check. loop_check caught a real speed jump at the loop seam.
- Hand: MakeHuman base mesh, fingers solved so every segment sits one finger radius from the handle.
- v7's black shapes, eyes and lines are looked up per pixel from each skin point's position on the original body, so they stick to the muscles. Storing them per vertex broke thin lines into dashes.
- Hair is 3D spikes; highlights are fixed to the hair.
- Old labels had arm points marked "head"; always limit face edits by height.
- Do not let the dumbbells cast shadows on the bench, the shape goes blobby. EEVEE took 79 s for a test scene here (no GPU); Cycles at 1 sample is the fast option.

### v8 update: real depth in the chest and arms
Extra first step: `EL=0.221,0.030,1.120 WR=0.270,-0.046,0.952 python3 cel8_scene.py base_relax.blend /tmp/x` (writes v8/model_A.blend), then build8, bind8, run8, film8.
- The flat chest was mostly a rig fault: arms were fused to the ribs, so posing them folded the pecs. Fuse the muscles with the arms held 36 degrees out, and never let upper-arm weight reach the sternum.
- Check the pose as plain grey clay before inking; faults that ink hides show at once.
- Five skin tones: light, base, half (#bd8c78), shadow, deep (#75494a). Edges come from lighting plus a relief map (muscle belly positive, groove negative), and the relief is also pushed into the mesh.
- Camera 46 degrees round shows both pecs and both hands. Bench shadow is the arm outline shifted, not a cast shadow.

## v8 polish pass (still ink, ink9.py + cut9.py)
- Diffuse light along the surface only, then cut each tone mask with long straights: crisp planes, no wobble.
- Keep long overlap contours (arm over back, chin over neck); drop short ones, they read as floating streaks.
- Muscle cutaway: one opening with the arm outline as its edge. Separate tapering strips looked like claws.
- `bash run9.sh 1` renders the still; `CUT=1 python3 ink9.py cut 1` adds the cutaway. The animation still uses ink8.py.

## The "mix" look on the whole gold model (Dec 24 2026, user's chosen style)
- `mixink.py` turns any render of the gold model into the look of thumbnail v47, with nothing placed by hand. It needs the three passes `render.py` writes (toon, `_id`, `_n`).
- Standing: `bash stand_gold.sh front|34|side|back`, then `python3 mixink.py st_front out.png 0` (angle 0/35/90/180). Posed: `bash pose_gold.sh name P2 "{'az':30,'el':4,'lens':50}"`, then `SC=.6 python3 mixink.py name out.png 30`. About 1 min render + 1 min ink per picture.
- How: muscle ids are merged into the ~30 shapes an artist would draw and their map is blurred per group, so each border is one calm curve. Line weight follows how sharply the surface turns across the border; dark creases swell into black wedges. Shading = 45% old painted tones + 55% light from the smoothed surface, cut into 7 flat tones inside each muscle.
- `SC` is the drawing scale (1 = the 3200 px thumbnail figure).
- Known weak spots: fists have no finger lines, no ear in the side view, the back is lit very evenly, waistband crumples when the hips twist.
- `render.py`: the back view is now lit from the same screen side as the others.

## Refined mix (Dec 24 2026): proportions fixed in the model, calmer cel planes
- Use `stand_gold2.sh` / `pose_gold2.sh` + `mixink2.py` (they replace the first mix scripts). Back view: `LIGHT="-.80,-.02,.34" WO=.2 python3 mixink2.py s2_back out.png 180`, or it comes out nearly all lit.
- Proportions live in the `FIX` line of those scripts: waist and hips `PROP` (.212, .165; measured waist +11%), `PECFLAT` lifts whatever hangs below the pec line, the abdominal part of the pec is hidden (it made the pointed corners), `ARMX` .30 at .24 builds the upper forearm (up to +36%). `meas.py` measures torso and forearm widths.
- Shorts are fitted to every body point near the hips, so thick forearms must be excluded (fixed in `render.py`).
- Fewer tones (5), large minimum patch size and long straight edges read as deliberate; many small tones read as blotches.
- Thumbnail v48 = v47 with the same calmer shading (`build48.sh`), same drawing and layout.

## Old shading on the clean drawing (Dec 24 2026)
- When the user says "the old shading" they mean the ORIGINAL yellow thumbnail (v41), not the previous version.
- `mixink3.py` (any view, on the `s2_*` renders with the fixed proportions) and `build49.sh` (thumbnail v49): about 75% original painted tones, only the original's five golds with hard steps, no black creases, smallest specks removed.
- Line widths measured on the original at 3200 px: outline an even 10, inside about 7. The mix had drifted to 12-13 outside and up to 21 in the creases.
- Back view: `LIGHT="-.80,-.02,.34" WO=.6`.

## Leaner calisthenics build (Dec 24 2026)
- `stand_gold3.sh` / `pose_gold3.sh` (same as the *2 scripts plus less muscle padding: `UPPER` 2.9 to .95, `PECF` 2.0 to .65, `LEGF` 1.0 to .40, `INFLATE` .0095 to .0086, forearm `ARMX` .30 to .16). Skeleton, height and waist are unchanged. Ink with `mixink3.py`.
- UPPER .5 / PECF .35 went too far: arms look thin. UPPER 1.55 is hardly visible.
- With less padding the lower traps sink under the lats and the back loses its V: `TRAPLOW=2.7` keeps them on top. Their tips also swap sides at the spine; `mixink3.py` now keeps each side's main piece.

## Abs and butt pass (Dec 24)
- Abs read as flat when they are drawn with lines. `mixink4.py` keeps only the centre line and shades each ab as a rounded pad (light upper left, dark lower right).
- `GLUTE=(-0.03,0.90,0.13)` stops the butt bulging. In the side view the shorts hang straight from seat to hem.
- `TRAPLOW=2.7` is for the BACK view only. In side, 3/4 and posed views it makes an upper back hump.
- Forearm lines that hook back at the elbow are trimmed.
- Still weak: fists without fingers, crumpled waistband in twisted poses, no ear in side view, not tested in motion. The side view shorts fix is drawn per picture (camera 57 to 120 degrees), so it may pop in a turning shot.

## Side abs (Dec 24)
- `mixink5.py` is now the current inker. It adds three slanted shaded blocks per side, running down and in towards the abs, with no lines. Strength is `OBL` (default 1, 0 = off, .6 = softer).
- Flatten the old shading under the blocks first, or they look scratchy.
- The back view is unchanged.

## Lean pass (Dec 24)
- Current files: `mixink6.py`, `stand_gold4.sh`, `pose_gold4.sh`.
- Smaller muscles do not read as leaner. Separation does: each muscle head of the shoulder, chest and arm gets a lit edge and a shaded edge (`CUT`, default 1).
- Chest outline: the breastbone is split evenly between the pecs, so the middle line is straight and both sides match.
- Abs softened with `ABK=.60`, side abs with `OBL=.75`.
- Model: `UPPER=1.10`, `DELTF=0.18` (no ball shoulders), `TRAPF=0.30`, `LATF=0.35` (no step on the upper back), `TRAPLOW=1.1` on the back view only.
- Draw one full size view at a time. Two at once can run out of memory.

## Fuller build, fitted shorts, no straps (Dec 25)
- Current files: `mixink7.py`, `stand_gold5.sh`, `pose_gold5.sh`.
- No lines between the neck and the chest: neckline plus shoulder lines read as tank top straps. The shoulder/chest line is only drawn by the armpit.
- Build: `UPPER=2.30 PECF=1.40 DELTF=1.15 TRAPF=1.05 LATF=1.50 LEGF=1.35 ARMX=(0.34,...)`, waist a little wider. The previous build (1.10 / 0.65 / 0.40 legs) looked malnourished.
- Shorts were measured around hidden hip tissue. `SHORTS=dict(fit=1,...)` fits them to the visible body.
- Abs: narrower blocks, `ABK=.62`, `OBL=.60`.
- Still weak: small step on the upper back in the side view (`LATF` against `TRAPF`), one finger touching the shorts in the 3/4 view, fists without fingers.

## Traps, fists, forearm (Dec 25)
- Current files: `mixink8.py`, `stand_gold6.sh`, `pose_gold6.sh`.
- `TRAPUP=0.60` lifts the upper traps into a slope from neck to shoulder. 1.0 swallows the neck.
- `LATF=1.15` removes the upper back step in the side view.
- `HANDSPLIT=1` gives each finger of a fist its own part, so knuckles and fingers get lines. Fists only.
- Forearm shading used to skip any muscle with "ulna" in its name. Fixed.
- New pose `P7`: palms up wrist curl.

## The rebuild (Dec 25)
- The straps, humps, loops and wrinkled waistband came from 559 loose anatomy pieces overlapping. Fused into one skin with a skeleton: see `character/README.md`.
- Current inker: `mixink9.py`. The light now turns with the camera (`shoot.py`).
- QuadriFlow refuses meshes with edges under 0.0001 units: scale up 100x and keep triangles a real size.
- Mirror the mesh at the centre, or the spine and chest lines go jagged.

## No neck line (Dec 25)
- No lines on the neck in any view, they read as a collar. The chin is shown by a shadow on the true underside of the jaw (from the normals).
- Face, neck and upper chest are shaded as one area, otherwise a faint seam shows where the line was.

## Chin (Dec 25)
- Front facing views: a rounded chin curve centred under the eyes, face stays lit down to it, deepest brown right under it, mid brown fading down the neck. A flat shadow in one tone makes the face run into the neck.
- Side view, or eyes hidden: the older jaw shadow is used.
- Even two small pictures at once can run out of memory. Draw one at a time.

## Anime shading from real light (Dec 25)
- Current drawing step: `shoot.py`, then `light.py` (same arguments, adds sunlight with cast shadows and crease depth), then `anime_ink.py` in place of `mixink9.py`.
- Recipe: few crisp shadow shapes, muscles painted softly inside them, darkest tone only in creases, thin warm glow where light meets shadow. No hand made ab, rib or chin patches.
- Tried and dropped: only flat shapes (abs vanish, washed out), and boosting the detail into crisp shapes (patchy, greasy).
- `DOWN=.5` gives a preview in about 17 s. Full size front view: about 95 s.
- `mixink9.py` is the previous flatter look.

## Skin tone (Dec 25)
- `skin_tone.py` runs last, after `anime_ink.py`, about 1 s per picture. It recolors the finished gold art, so gold and skin versions always match.
- It also adds contrast to the form (abs, chin), turns the hair glints cool, removes thin hair shadows on the cheek when the eyes are visible, and cleans the shorts.
- Pictures sit on a cool light gray so the warm skin stands out.
- The model files and the thumbnail are still gold.

## Thumbnail v50: arm at the lens (Dec 25)
- First thumbnail made from the rebuilt 3D character. Pose `TH5`, 14.6 mm lens about 40 cm from the forearm. Words sit on walls that shrink towards him, with the arm slashing between them.
- Palette: charcoal, skin, off white, one red (muscle and GROW).
- Shot settings: `shoot.py th TH5 "{'az':35,'el':0,'pos':(0.12,-0.633,1.192),'look':(-0.055,-0.216,1.418),'lens':14.6,'roll':0,'res':(2240,1260)}"`, then `light.py` with the same arguments, `SC=.62 anime_ink.py ... 35`, `skin_tone.py`, `thumb_forearm.py`.
- `near.py` tests six cameras in a few seconds.
- The open forearm is drawn on top (five simplified muscles), it is not exact anatomy.

## Lines with depth (Dec 25)
- Same thickness everywhere reads as sloppy and flat. In `anime_ink.py` each line now slides into the real groove (`FOLD`, from where the surface normals meet), gets thicker with depth and shadow, vanishes where the body is flat, and tapers at both ends.
- Outline: thin on the lit side, heavy underneath and away from the light.
- No line down the stomach: a short stroke under the chest, a navel, shading does the rest. The spine is broken into short strokes, and the trap V is no longer drawn.

## Stomach (Dec 25)
- `character/6_belly.py` runs after `4_build.py` (before `5_check_export.py`). From the side the ribs stuck out almost as far as the chest and the waist caved in about 5 cm. Ribs now sit about 1 cm further back, the lower belly up to 1 cm further out, and the pits beside the arm are filled.
- Finger lines now taper like the rest.
- Poses for the sheets can be shot at `'res':(1320,1560)` with `SC=.36`: same look at sheet size, much faster.

### Upper stomach bulge in 3/4 (Dec 25, second pass)
- The first pass only moved the middle. The ribs either side still stuck out about 2 cm past it, because the "leave the arm alone" guard used bone weights and the ribs carry up to .36 upper-arm weight. Pick body areas by muscle label, not bone weight.
- `6_belly.py` now pulls anything in front of a smooth wall back to it and blends it into the chest over about 15 cm. A sudden step makes a shelf and dark blobs.
- `skin_tone.py` paints a thin even shadow under the chest; `anime_ink.py` removes the lopsided cast one over the abs and keeps the line under the chest unbroken.
- `HALF=50 python3 shoot.py ...` then `SC=.31` gives a quick two-view test. Always check 3/4 as well as side.

## Sides (Dec 25)
- `character/7_sides.py` runs once after `6_belly.py`, before `5_check_export.py`. The lumps by the armpits were skin that moves with the arm, bulging about 1.5 cm at chest height. Every height is now squeezed to one straight taper; the back (y > 0) is left alone so it keeps its V.
- Fit the width with a wide average. Fitting each height on its own leaves horizontal stripes on the ribs in the side view.
- `anime_ink.py`: the line between body and arm is one calm sweep, and the big stomach shadow has a smoother edge.

## Stomach definition (Dec 25)
- `character/8_abs.py` runs once after `7_sides.py`, before `5_check_export.py`. It wipes the old uneven dips, then sculpts soft pads for the abs and side abs plus a hint of the V. `ABS=.68` sets the strength (1 = too ripped and shiny).
- Side abs as grooves look like gills or bare ribs. Use soft raised pads instead.
- `anime_ink.py`: the stomach faces away from the light, so it is lifted to the chest's brightness, with weaker highlights to stay matte.

## Torso depth (Dec 25)
- The trunk was nearly flat from side to side, so shading alone could not fix the "wall" look. `8_abs.py` now also wraps the sides back by up to 2 cm, sinks the edge of the abs so they stand up as a column, and has stronger side abs and V (`ABS=1`).
- `anime_ink.py`: both sides of the trunk roll into shade by how far they turn from the camera, and the grooves cut into the big shadow shape.
- Send one before/after picture per change, not every sheet. The pose sheet and thumbnail in the repo are from before this change.

## Natural abs (Dec 26)
- Evenly spaced, mirrored, equally dark rows look stamped on. `8_abs.py` now uses soft mounds with uneven spacing, one side about 7 mm higher than the other, strongest in the middle row and fading lower down; the side abs are two broad swells. The rounded trunk stays. Strength is `ABS=1.45` on these softer shapes.
- The abs are uneven on purpose, so `5_check_export.py` now reports a left/right mismatch of about 2.3 mm. That is expected.
- `anime_ink.py`: stomach detail is blurred more than the rest of the body, and the shadow corner under the chest is rounded.

## Thumbnail scene (Dec 26)
- Flat type on a grey glow read as lazy. `thumb_scene.py` now builds a dark training hall and solid 3D words in Blender, seen through the same camera as the character, so the ceiling lights lead to him. `thumb_tex.py` paints the word faces: GROW is muscle like the open forearm, WON'T is bone white. Colours: charcoal, bone, muscle red, skin.
- Order (inside `rig/`): shoot + light `th`, `anime_ink`, `skin_tone`, `thumb_tex.py`, `thumb_scene.py` (about 6 min full size, `PCT=50 SPP=24` for a 1 min preview), then `thumb_forearm.py`.
- Noise textures for muscle and bone looked like wood. Painted textures work. Keep the letters a deeper red than the forearm, or they steal the attention.

## Thumbnail research and the A/B pair (Dec 26)
- From YouTube itself: 11 of Captain Workout's 15 most viewed videos use a before/after split; his forearm one has 3.1M views. Backgrounds are calm blue, words are 1-3 and white with a dark outline, red marks the muscle or problem. His flops use the same blue, so topic matters more than color.
- A = `thumb_a.py` (same pose, blue hall, words together, only the muscle is red; words from `thumb_words.py`). B = `thumb_b.py` (split, same pose twice, only the arm differs).
- `ARM=upper,elbow,forearm,wrist python3 shoot.py ...` changes the left arm's thickness (skinny .76,.74,.58,.80; big 1.06,1.04,1.26,1.10). Use the same ARM for light.py. A sharply bent elbow makes a thick forearm look like a drumstick; keep the arm nearly straight.

## Fist (Dec 26)
- Curling the fingers tighter in 3D barely helps from the thumb side: the hand mesh is too simple. `fist_paint.py` hand-draws the fist (folded index, thumb with joints and nail, separate fingers) over the punch shot, after `skin_tone.py` and before `thumb_a.py`. It only fits this one camera; other poses still have the simple 3D fist.
- Order: `python3 fist_paint.py rig/th_s.png rig/th rig/thf_s.png` (same for ts and tb), then the cutouts, then `thumb_b.py` / `thumb_a.py`.

## Final thumbnail choice (Dec 26)
- The split version was dropped: it looked cheap and "WILL GROW" sounds awkward. The hero shot stays.
- Words are now one small, flat, white line at the top (Poppins Bold Italic, "THIS WON'T GROW"), no outline or 3D. Rule: the whole idea must be clear from the thumbnail alone, in one look.
- `thumb_a.py` draws the words itself: `TXT=top|low`, `FZ` = size, `COL` = color. `thumb_words.py` is no longer needed.

## Flat background (Dec 26)
- Simple beats realistic for thumbnails in this niche. Final look: one flat light blue (`#a9d0f7`), near-black words (`#101418`), no hall, glow, shadow or vignette. Make it with `BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`.
- White words need a darker blue (`#5f9fe8`); on light blue they fade at phone size.
- Words are now just "WON'T GROW" (`FZ=128`), centered over his head.

## Flat skin (Dec 26)
- `FLATSKIN=1` in `thumb_a.py` turns his skin into two flat tones (light and shade) with clean edges; ink lines, hair, eyes, nail and the red forearm stay. Full command for the final thumbnail: `FLATSKIN=1 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`.
- A third, darker tone under the chin reads as an open mouth or a beard. Leave it out.
- Fully flat skin (`FLATSKIN=1`) was rejected: it wipes out the muscle and the forearm looks stuck on. The value is now a strength from 0 to 1; the final thumbnail uses `FLATSKIN=.45`, which keeps the muscle shading and softens the smudges.
- `lock()` in `thumb_a.py` draws a strand that joins the loose piece of hair over his eye to the fringe. It only fits this shot; in the 3D model that strand still floats.

## New hands, hair and back (Dec 26)
- Order after `8_abs.py`: `9_hands.py`, `10_hair.py`, `11_body.py`, then `5_check_export.py`.
- Hands: the old fingers were one fused block. New ones are smooth shapes blended around the finger bones that were already there, so the rig, sliders and poses still work. Stitch the wrist by angle round the arm; Blender's bridge tool twists it. Only delete faces that belong to the arm bones, or thigh skin goes too.
- Hair: 50 big tapered locks that all start at the crown and follow the head, letting go near the tip. Rows of separate petals look like an artichoke. Edit the list of tips in `10_hair.py`; it can be run again on its own.
- Quick shape check: `CLAY=1 QUICK=1` with `shoot.py`, or `look2.py` for many angles at once (about 3 s each).
- `anime_ink.py` draws hair in four flat tones from the planes of each lock, shades the back as one area, and joins the leg muscles so shadows stay clean.

## Hair: keep his original (Dec 26)
- The rebuilt hair (50 big locks) was rejected: the direction and outline were not his. **Keep the messy original silhouette and strand directions.** `10_hair.py` now takes the hair from `golden_guy_v1.blend` unchanged and only lifts strands that dip into the forehead (that dip was the "loose" strand over his eye).
- `anime_ink.py` draws it near-black with a few clean streaks of shine. `OLDHAIR=1` gives the old paint.
- If only the hair changes, blank the shot below row 1150, redraw, and blend the head into the old picture (about 20 s a view).

## Hair is final: leave it alone (Dec 26)
- Three redesigns were tried (50 big locks, new 3D spikes, hand-drawn spikes with angular light). He preferred the earlier hair every time.
- **The approved hair is the one in `Model.png`, `Front.png` and `Three quarter.png`**: messy outline, soft irregular shine. Do not redraw it unless asked, and then change one small spot at a time.
- What was actually wrong with the hair, in his words: weird angles and directions at certain points. He wants a clear, messy anime mod cut, like the current one but more refined.
- `pipeline/hair_locks.py` (waiting for his OK, results in `renders/hair_options/`): every spike points down and out, big and small mixed, edges slightly curved; the uneven shine is kept but stretched along the way the hair falls. Drawn on the front and 3/4 pictures only; the 3D model still has the earlier hair.
- Next note from him: better, but too uniform. Fix: big clumps beside thin strands, uneven gaps, bangs swept to one side, crown off center, six locks crossing the rest, large dark areas between the patches of shine.
- Top roughed up on his request: uneven tufts at the crown that lean the way the hair falls. Tufts that lift at the ends read as horns, and a level row of them reads as a flat top.

## The mod cut is on the 3D model (Dec 26) - replaces "leave it alone" above
- `character/12_hair_modcut.py` builds about 160 curved strands from the tips typed in `pipeline/hair_locks.py`, so front and 3/4 match the approved drawings; the rest of the head is filled with uneven strands. Run it after 9-11; it starts from `golden_guy_hair1.blend` (saved here as `golden_guy_old_hair.blend`).
- Shine is stored on the strands (attribute `shine`), rendered by `shoot.py` as `_h.png` and painted by `anime_ink.py` with the tones in `hair_shade.py`. It sticks to the hair when he moves.
- `peek.py out.png 0 35 90 180` shows the painted head from any side in 7 seconds. Use it before the full drawing (75 s a view).
- Middle bang must sit dead centre (x = 0), or it covers his far eye in the 3/4 view. Side spikes need real thickness, or they turn to threads when seen edge-on.
- The thumbnail still has the earlier hair.

## Thumbnail v51: the new hair (Dec 26)
- Only the head was replaced; body, fist, forearm, words and background are pixel for pixel v50. Steps: shoot, light and ink pose TH5 at double size (`HALF=200`, `SC=1.24 HSC=.62`) as `rig/t2`, also at normal size as `rig/tn`, then `thumb_head.py`, `fist_paint.py`, `BASE=rig/tc ... thumb_a.py`.
- `HSC` sets the hair's line scale on its own; small heads need double size or the tips go blunt.
- From a low camera the front of the crown becomes the outline and looks smooth. 3D tufts there point at the camera and turn into horns, so the few top tufts are drawn by hand in `thumb_head.py`.

## Thumbnail v52: the forearm muscle (Dec 26)
- He said the old one looked like a sticker. Cause: a torn window with a pale rim, an outline and a drop shadow, filled with even stripes. Fix: the forearm itself is muscle from edge to edge, inside his own arm outline.
- `pipeline/muscle_paint.py`: six muscles with their own swell and taper, red ending in points on pale tendons, four flat reds lit like his skin, his ink colour between them. Skin ends in one clean curve at the elbow and wrist. No rim, no shadow, hardly any fibre noise (it turns to grain). The old window is kept in `old_muscle_window.txt`.

## Thumbnail v53: muscle drawn the way Yellow Dude's is (Dec 26)
- v52's flat stripes with a hard cuff were "still not good". He sent a Yellow Dude thumbnail as the bar. What carries it: few plump muscles, hand-drawn fibres, pale streaks gathered on the bulge, white tendons that feather into the red, bone showing between, skin that fades in with brush strokes.
- `pipeline/muscle_paint.py` draws exactly that as tapered vector strokes at 3x size (4 muscles, 1 bone). `muscle_paint_v52.py` is the flat version.
- v54: he wanted the red to go further up and blend into the arm. The muscles now run past the elbow into the upper arm and stop before the armpit line. Each one thins out on its own: long strokes of skin-red, then red, laid straight on the skin at different lengths, with the arm's own light over them. No mask edge. Past the elbow the fibres must carry straight on, or they bend like tentacles.

## Close-up thumbnail (Dec 26)
- Why the punch version fell short of Yellow Dude's: 72% empty background (theirs 32%), the muscle was 4% of the picture (theirs 6.5%), nothing in the picture itself said "won't grow", red on tan has little contrast. Check layout and story before polishing details.
- `Thumbnail_closeup.png`: huge dumbbell, skinny open forearm across the frame, his face behind it. 38% empty, 5.9% red. The forearm is dark grey inside so bone and red stand out.
- `shoot_closeup.sh` (pose `CV(-72,-52,-14,14,22)`, `ARM=1.04,.95,.70,.88` thins the forearm), then `FLAT=.8 python3 thumb_b.py out.png`. `shoot.py` now saves where the left fist grips, so props can be drawn in the hand. `look3.py` previews poses with the dumbbell sketched on.
- The bottom right corner stays free of anything important: the video length sits there.

## Decision (Dec 26): the punch thumbnail is the one
- He compared both and said the punch (`Thumbnail_v54.png`, copied to `FINAL_forearms.png`) looks way better. The close-up is in `renders/thumbnails/not_used/`. Being closer to Yellow Dude's numbers (empty space, amount of red) did not make it better to him: keep the punch pose, the whole upper body and the open space.

## Thumbnail v55: one drawing style, more contrast (Dec 26, waiting for his OK; v54 is still FINAL)
- Skin now has four clean tones with crisp edges (`skin_brush.py`, `BRUSH=1`) instead of airbrushed shading, so it matches the inked muscle. Purer reds, near-black gaps, whiter bone, less red tint on the skin.
- Tried and dropped: noise-feathered shade edges (looks like fur) and ink strokes on chest and shoulder (look like scratches, and he dislikes lines there). Only five short strokes on his side and rear shoulder stay.
- Dark islands of shade read as a mouth or a bubble: lift them to the next tone.

## Thumbnail v56: chain and padlock (Dec 26, his pick from five ideas; waiting for his OK)
- Question it raises: "what's holding his forearm back?" `pipeline/chain.py` (`CHAIN=1`, on top of `BRUSH=1`) lays links round the arm in three turns so they turn away at its edges, with a contact shadow pressed into the muscle, and hangs a brass padlock below the arm on the empty blue.
- Links must be about 69 px long to read on a phone. Turns must end on the arm's outline, not on the upper arm. Lock hangs from the middle turn so it clears his other fist.
- Full command: `CHAIN=1 BRUSH=1 BASE=rig/tc FLATSKIN=.45 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`
- v56 note from him: the chain did not look realistic or match the character; the muscle should try to bulge out and fail. v57 (`chain.py`): the drawing itself is stretched across the arm (`SWELL`, 1.5) so it swells between two turns and is pinched to .84 under them; the muscle closes over the outer edge of the links; dark steel lock with real thickness, clamped on the arm in the same tones and ink as him. No bright gold, no dangling. With `CHAIN=1` the forearm is all red muscle, no bone. Three turns cut the arm into too many lumps; two is right.

## Thumbnail v58: chain, lock and bulging muscle in real 3D (Dec 26, waiting for his OK)
- v56 and v57 were painted flat on top and he said they looked like a PNG or a cutout. **Any prop that touches him must be built in 3D, in his pose, with his camera, light and ink. Never paint props on in 2D.**
- `character/chain3d.py c3`: measures his forearm, builds a new muscle surface (seven strands, bulge `SW` between two turns, pinch `PN` under them, bends along the upper arm past the elbow), wraps real links round it, adds a lock, and renders light, ids, normals, depth and arm coordinates (45 s). Settings through `PRM="{...}"`.
- `pipeline/chain_ink.py` turns those into his style: few clean tones, streaks that run along the muscle, ink from overlaps and creases, thicker on the dark side. Run with the same command as v56 (`CHAIN=1 BRUSH=1 ...`).

## Thumbnail v59: solid muscle, new angle, real fist
- No fading between muscle and skin. The muscle is its own closed 3D shape with an outline, ending in a rounded belly at the elbow and one pale pointed tendon at the wrist. A straight or white cuff at the wrist looks like a boxing glove; ragged tips look like torn cloth.
- Few fat muscles beat many thin strands. Muscle bulges between two chain turns; the lock sits near the wrist so it doesn't hide the bulge.
- Camera is low and close to the fist. Stop the muscle just short of the elbow so real upper-arm skin shows behind it, otherwise it looks like a flared sleeve.
- Fist: forearm twist -112, palm shortened (HS=.86), thumb over the fingers (FIST, FISTS=L). Automatic ink loses finger lines, so handline.py gives the true finger edges and the final lines are smooth tapered strokes (STK in thumb_c.py).
- Build: `. v59_env.sh`; `chain3d_b.py d3` (1 min); `handline.py hl`; `v59_body.sh` (3 min); `thumb_c.py out.png` (5 s).

## v59 rejected ("way worse, go back")
- v58 is the current forearm thumbnail again. Keep its camera, arm, fist and hair. The v59 low camera, short swollen muscle and re-posed fist were all changed at once and rejected: from now on change one thing at a time on v58.
- Still open from before v59: he does not like the muscle fading into the skin on v58.

## Thumbnail v60: no lock, solid muscle (current)
- Lock and chain removed at his request. Same pose, fist, face, words and background as v58; only the forearm changed.
- `muscle_solid.py` (`SOLID=1`): four closed, inked muscles that end in points at elbow and wrist. No fading, no bone, no black gap (those looked like a blade and broke up the red).
- Command: `SOLID=1 BRUSH=1 BASE=rig/tc FLATSKIN=.45 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`

## Thumbnail v61: real forearm anatomy (current)
- He said v60's four strips were not accurate and did not cover the whole forearm, and sent two anatomy pictures. Never invent muscle strips: look up which muscle faces the camera in the shot's id map (`rig/tc_id.png`, names in `tc_ids.json`).
- From this camera (thumb side): brachioradialis on top, extensor carpi radialis longus and brevis below it, extensor digitorum along the lower edge, anconeus at the elbow, flexors along the upper edge, the two thumb muscles crossing the tendons near the wrist.
- `muscle_anatomy.py` (`SOLID=2`): neighbouring muscles share one border curve, so there are no gaps. Red starts exactly at the elbow crease and ends in pale tendons at the wrist. Clean inked edges, no fading.
- Command: `SOLID=2 BRUSH=1 BASE=rig/tc FLATSKIN=.45 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`

## Thumbnail v62: muscles that connect at both ends (current)
- He said v61 looked like a sticker that cuts off at wrist and elbow. **Never end the red at a line.** Each muscle must taper in at its real origin (brachioradialis up into the groove on the upper arm, extensors from the outer elbow with a short pale tendon) and run on as a tendon to where it attaches.
- Pale tendons drawn all the way over the hand look like claws. They go over the wrist, then continue under the skin of the hand as raised ridges (light on top, shade below, one thin line) to the knuckles and thumb.
- `muscle_anatomy2.py` (`SOLID=3`), all points in picture coordinates. Command: `SOLID=3 BRUSH=1 BASE=rig/tc FLATSKIN=.45 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`

## Back to v55 (Dec 26, evening): current forearm thumbnail
- After v58-v62 he sent a screenshot of v55 and said he likes it more. v62 "takes up too much space, looks extremely unnatural and doesn't fade in nicely".
- What to keep: red only on the forearm belly, pale tendons and bone toward the wrist, soft brush-stroke fade into the skin at the elbow. This replaces the earlier "no fading" and "cover the whole forearm" notes.
- Any later change starts from v55 and touches one small thing at a time.
- Command: `BRUSH=1 BASE=rig/tc FLATSKIN=.45 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png` (no CHAIN, no SOLID)

## Thumbnail v63: colour-coded muscles (test, waiting for his OK; v55 is still the plain red one)
- v55 with its soft fade; each muscle has its own colour as in his anatomy chart: brachioradialis red-orange, extensor carpi radialis blue, extensor digitorum yellow, extensor digiti minimi green, extensor carpi ulnaris purple, anconeus orange. Bone and black gap removed.
- A blue tendon looks like the background showing through; keep tendons ivory.
- `SOLID=4` in the v55 command. The same palettes (`PAL` in `muscle_color.py`) can light up one muscle at a time in the video.

## Thumbnail v64: colour-coded, real proportions
- He noticed v63's muscles were evened out so each colour would show. Sizes now follow the model's visible widths from this camera (thumb side, upper forearm): brachioradialis about 45-55%, extensor carpi radialis (both) about 40%, the rest thin along the lower edge. Do not widen a muscle just to show its colour.
- `B0..B5` borders in `muscle_color.py` history: neighbouring muscles share a border, so no gaps. `SOLID=4`.

## Thumbnail v65: vibrant, high-contrast colours
- Same drawing as v64, only the palette (`PAL`) changed: pure bases, much darker shadow tones, near-white highlights. Blue must be a deep royal blue so it separates from the light blue background.

## Thumbnail v66: calmer colours, same light as his skin
- v65 was "too vibrant and doesn't match the lighting". Colours are now about 40% of the way from v64 to v65.
- Anything painted on him must be multiplied by his own arm light (`lt_` in `muscle_color.py`, strength `LGT=.85`): warm shade along the lower edge, light on top. Highlights are cream, never pure white, and muscles on the shaded half get weaker highlights.

## v64 is the current forearm thumbnail (Dec 26, 8:28 pm)
- He looked at v65 (too vibrant, wrong lighting) and v66 (calmer, lit like the skin) and went back to v64: soft anatomy-chart colours, real proportions, soft fade. `muscle_color.py` is the v64 version again; the v66 one is kept as `muscle_color_v66.py`.
- Command: `SOLID=4 BRUSH=1 BASE=rig/tc FLATSKIN=.45 FZ=128 BG='#a9d0f7' COL='#101418' python3 thumb_a.py out.png`

## Thumbnail v67: arrow from the words to the forearm
- v64 plus `python3 arrow.py Thumbnail_v64.png Thumbnail_v67.png`. S-curve in the same near-black as the words, thin at the "W", thick at the head, landing straight down on the red muscle without touching the arm. A plain C-curve slid along the arm and looked like it pointed past it.

## Thumbnail v68: simple thin arrow
- The big S arrow from the side of the "W" (v67) looked weird to him. The arrow now drops straight from under "WON'T" to the forearm: thin, even width, one slight twist, small head. `arrow.py` holds this version.

## Thumbnail v69: fills the frame
- He said v68 was mostly empty space. Same drawing zoomed in 24%, "WON'T GROW" stacked in the empty corner under the arm, short curved arrow up to the forearm. Words between fist and head (layout B) still left the bottom left empty.
- Build: v64 command with `COL='#a9d0f7'` (words invisible) to `clean.png`, then `python3 fill.py clean.png out.png A`.

## Thumbnail v70: tilted and closer
- v69 "still feels too empty". A steep diagonal arm always leaves two empty triangles, so zooming alone does not help. Tilt the whole figure 16 degrees into the punch: the space becomes one block above the arm, filled by "WON'T GROW" on one line and the arrow. Figure is 48% bigger than v68.
- `python3 fill.py clean_tall.png out.png C`. `clean_tall.png` = v64 without words, with 90 extra rows at the bottom.

## v69 is the current thumbnail again (Dec 27)
- He said v69 "still feels too empty" as a comment, not a request; v70 (tilted, closer) was not asked for and he had it undone. A comment on how something feels is not an instruction to change it: answer it, and wait for him to ask.

## Thumbnail v71: tape measure round the forearm
- He picked the tape measure to fill the space above the arm on v69 and wanted it done properly. Nothing else on v69 changed.
- `character/tape3d.py tp` (run in rig/, about 5 min; `FAST=1` for a 30 s look): a flat 20 mm tape in 3D with the same pose, camera and lens. The ring is the convex hull of the arm's cross-section, so it sits taut. The bone line is 15 mm off the arm's middle, so find the middle first or the front of the ring sinks into the arm. Loose end = spline through picture points `KN`; `LAM` keeps its printed face towards the camera.
- `pipeline/tape_ink.py v69.png out.png`: real inch marks from the tape's true length, steel tips, three flat yellows, his ink, contact shadow on the muscle.
