# Golden Guy, rebuilt character

`golden_guy.blend` (Blender 5.x) is the character. `golden_guy.glb` is for other 3D apps: skin and skeleton only, plain colours, no sliders or targets.

| | Old | New |
|---|---|---|
| Separate meshes | 559 | 4 (Body, Shorts, Hair, Eyes) |
| Faces | 728,601 | 77,131 (45,215 body) |
| Skeleton | none | 63 bones |

- **Body** is one closed skin with identical left and right sides, almost all quads. The muscles are a face attribute called `muscle`; names are in `Body["muscles"]`.
- **Controls** (bone custom properties): `Lhand["fist"]` 0 to 1, `Llo["twist"]` degrees, `Lhand["use_target"]` and `Lft["use_target"]` 0 to 1 make the arm or leg follow `Lhand_ik` / `Lfoot_ik`. Same with R.
- **Draw a picture:** `python3 shoot.py name P5 "{'az':40,'el':6,'lens':50}"`, then `SC=.6 python3 mixink9.py name out.png 40`. Standing views: `python3 shoot.py name REST 90`, then `python3 mixink9.py name out.png 90` (back view: add `LIGHT="-.80,-.02,.34" WO=.6`).
- **Rebuild:** run 0a and 0b in the pipeline folder, then 1 to 5 in order. Step 1 runs twice, the second time on the back model into `parts_back.pkl`. Paths inside the scripts point at the original work folder.
- **Not tested yet:** moving video.
