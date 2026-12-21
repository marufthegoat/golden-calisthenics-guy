# How the pipeline works

```
ecorche.glb ──► render.py (Blender, headless) ──► NAME.png   colour (flat toon emission)
                    ▲                              NAME_id.png  per-mesh ID pass
   rawhead.sh / *.env / poses.py                  NAME_ids.json  mesh-name list
   (settings passed as Python globals)            NAME_n.png  normals pass, NAME_raw.png
                                                         │
          tonefix.py → lines2.py → hairlines.py → eyeglow.py ──► NAME_final.png
                                                         │
          fibers.py / cutaway.py / sweat.py / compose3.py ──► thumbnail
```

## Running a render

All settings are Python globals defined before `exec(open('render.py').read())`. The shell helpers build that string:

- `rawhead.sh`: `rh NAME VIEW ...` holds **the current default body** (all muscle-shaping values).
- `gold.env`: exports `$PAL` with the gold palette, rim light, back light, eyes and shorts.
- `goldfore.env`: gold plus the wrist-curl props (hex dumbbell, grip hands) and `$FOREPAL` (red anatomy forearm).
- `pose.sh` / `pose_hi.sh`: `posr NAME POSE CAM` = render at 1600 / 3200px, then the full 2D finish.
- `views_top.sh`: the hair style string that `posr` pulls in.

## Render passes and the ID decode

Every mesh gets a flat unique colour in the ID pass. Decode (OpenCV loads BGR):

```python
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)   # 1-based index into NAME_ids.json
```

All 2D scripts use this to find a body part's pixels by name (e.g. `HeadMerged`, `Hair`, a muscle name).

## Shading

`toon(name, cols, interp='CONSTANT')`: emission shader driven by a colour ramp on N·L (light from upper-left-front), plus an additive back light ramp and a rim (Layer Weight) ramp. With 7 colours the ramp stops come from `RAMPPOS`. The cartoon gold is a **3-tone** ramp (dark / mid / light, repeated stops) plus a highlight:

```
G5 = ['#7a4c07','#b37812','#b37812','#e6ad24','#e6ad24','#e6ad24','#f8d65e']
```

`tonefix.py NAME 11` then flattens leftover gradients into clean bands.

## Body shaping parameters (render.py globals)

| Global | What it does | Current value |
|---|---|---|
| `INFLATE` | general muscle inflation along normals | 0.0095 |
| `UPPER` | extra upper-body bulk multiplier | 2.9 |
| `PROP` | proportions: shoulder width, lats/V-taper, waist pinch, etc. | (0.14,0.26,0.22,1.08,0.90,0.16,1.0) |
| `PEC` (k,dz,yr,zr) | pec reshape | (1.0,0.0,-0.06,0.05) |
| `PECF` | pec inflation factor (used instead of heavy pec sculpting) | 2.0 |
| `PECNOAB` | skip the abdominal part of the pec (removes the "gap under the chest") | 1 |
| `SHEATHF` | rectus sheath inflation: fixes a sunken stomach in side view | 1.6 |
| `OBLF`, `OBLX` | external oblique inflation, restricted to its side portion | 1.6, (0.085,0.12) |
| `OBLCUT`, `OBLSPLIT` | split the oblique's front sheet into `ObliqueFront` | 0.085, 1 |
| `OBFF` | inflation of `ObliqueFront` | |
| `OBLG` | oblique groove sculpt (kept near zero) | (0.128,0.02,-0.002,0.95,1.20) |
| `FAFIX` | stops the forearms growing with the extra bulk | 0.0226 |
| `ABS` | ab definition | 0.22 |
| `LEGF` | leg bulk | 1.0 |
| `GLUTE`, `LBELLY` | glute and lower-belly shaping | see rawhead.sh |
| `DEPTH`, `BFC`, `BFW` | torso depth and back/front balance | see rawhead.sh |
| `HIDEP` | meshes hidden (includes `thoracolumbar fascia`, which made fins on the back) | |
| `ARMX` | arm offset/scale/radius (scale 1.0 = original size) | (0.0,1.0,0.3,0.55) |
| `HANDS3D` | procedural hands: sphere-hull fingers, `curl` per joint, radii, `cut` / `hidemed` | see rawhead.sh |
| `HEAD3D`, `HAIR`, `EYES` | planar cartoon head, spiky hair generator, eye shape | |
| `SHORTS` | black shorts: top/bottom height, hip bias, flare, lift | gold.env |
| `DUMBBELL`, `GRIPS` | hex dumbbell / barbell grip points | goldfore.env |
| `FOREARM` | red anatomy forearm palette, tendon colours (`tcols`), tendon range (`tend`), `anat` | goldfore.env |
| `CAM` | `az`, `el`, `lens`, `tgt`, `rad`, `off` | per shot |
| `RES` | output size | 1600 or 3200 |

## Posing (poses.py)

Pose dicts map bone groups to Euler rotations, applied by numpy linear blend skinning:
`spine chest neck head Lclav Lup Llo Lhand Lth Lsn Lft` (and R versions). `M(d)` mirrors left to right.

Flags:
- `_fist:'LR'`: closed hands
- `_db:'L'`: dumbbell in that hand
- `_bar:1`: barbell plus bench; fingers bend joint by joint until they touch the bar (no penetration)
- `_twL/_twR`: forearm pronation spread along the forearm by `_twist()` (avoids the candy-wrapper twist)
- `_rollL/_rollR`: extra wrist roll

Shorts and other cloth copy the skin weights of the nearest body vertex (cKDTree), so they follow the body in any pose.

## 2D finishing scripts

| Script | Job |
|---|---|
| `tonefix.py` | snap shading into flat cartoon bands |
| `lines2.py` | outlines and inner muscle lines from the ID pass; groups muscles so only meaningful borders draw (left/right pec split, quads, biceps/brachialis…); crease modes `abs` / `none`; `CMIN`, `LGROUP`, `LW` |
| `hairlines.py` | hair strand lines |
| `eyeglow.py` | eye finishing (glow strength 0 = none) |
| `fibers.py` | muscle-fibre streaks (`REDONLY`, `REDT`, `STREAK`) |
| `cutaway.py` | composite the anatomy pass through a skin window (`WINBASE` + `_win.json`, `MG`, `AMP`, `BW`, `SKC`) |
| `sweat.py` | glossy sweat streaks and beads on the face, runs on the neck/traps/shoulders, clear falling drops |
| `strain.py` | vein marks and shake lines (rejected look) |
| `compose3.py` | final 1280×720 thumbnail: background, character, Anton text, phone preview |
| `thumb.py`, `thumb2.py`, `magnify.py`, `thumb_forearm.py` | older thumbnail layouts (magnifier circle, side text) |
| `overlay2.py`, `closeface.py`, `smoothface*.py`, `finishface.py`, `medface.py`, `measure_face.py`, `earfix.py` | face design tools from the earlier phases |
| `views*.sh`, `color.sh`, `rawcolor.sh`, `shadow*.sh`, `fullhead.sh`, `opt.sh` | turnaround and colour-test batch scripts |
