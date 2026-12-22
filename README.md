# Golden Calisthenics Guy: cartoon fitness character pipeline

The main character for a faceless cartoon fitness YouTube channel (in the style of Yellow Dude and Captain Workout), plus everything used to make him: the 3D model, the Blender render pipeline, poses, the post-processing scripts that turn renders into cartoon art, the thumbnails, the channel research, and the notes on what worked and what didn't.

![Thumbnail v40](renders/thumbnails/Thumbnail_v40.png)

## What he is

- A muscular calisthenics athlete with an anime skin tone (One Punch Man style; originally gold, see `docs/LEARNINGS.md`): bulky chest, visible obliques, strong V-taper, black spiky anime hair, white eyes, black shorts.
- Built from the **Écorché** anatomy model (634 named muscle and bone meshes, CC BY-SA 4.0). Every muscle is a real separate mesh, which is what makes the anatomy cutaways possible (e.g. the red forearm muscles and wrist bones in the first thumbnail).
- Rendered headless in Blender with flat toon shading (a 3-tone cartoon gold ramp), then outlined and finished in 2D with Python/OpenCV/cairo.

## Repository layout

| Folder | What's in it |
|---|---|
| `model/` | `ecorche.glb` (the base mesh), its structure list, upstream licences and attribution |
| `pipeline/` | The working code: `render.py` (scene builder), `poses.py`, render wrappers (`rawhead.sh`, `pose.sh`, `pose_hi.sh`), colour/settings files (`*.env`), and every 2D post-process script |
| `pipeline/backups/` | Earlier versions of `render.py` and `rawhead.sh`, kept as a history of the design changes |
| `pipeline/debug/` | One-off inspection scripts (bone dumps, joint finders) |
| `pipeline/data/` | Small dumped data (bone list, head/profile arrays) used while designing |
| `shots/` | Exact steps for the current thumbnail shot |
| `renders/thumbnails/` | Every thumbnail version, v13 to v28, plus phone-size previews |
| `renders/delivered/` | Every turnaround, comparison and pose sheet shown during design |
| `renders/finals/` | Every finished single render (`*_final`), as 1400px JPGs |
| `renders/base/` | Full-res passes for the current thumbnail, so it can be re-composed without Blender |
| `character-2d/` | The earlier 2D/traced character phase (scripts and sheets) |
| `research/` | The channel research: data, analysis scripts and the report page |
| `docs/` | `LEARNINGS.md` (everything learned), `PIPELINE.md` (how the code works, parameter reference) |

## Quick start

Requirements: Blender 4.x Python module (`bpy`) or Blender with `--python`, plus `numpy scipy opencv-python cairocffi`. The thumbnail text uses the free **Anton** font (Google Fonts).

```bash
cd pipeline
source rawhead.sh        # defines rh(): the default model settings
source skin.env          # skin palette, eyes, shorts  -> sets $PAL (gold.env = old gold look)
source pose.sh           # defines posr NAME POSE CAM (1600px); pose_hi.sh for 3200px

# Pose P1 (front double-biceps-style) from a 3/4 camera
posr test P1 "{'az':35,'el':5,'lens':50,'tgt':'HeadMerged','rad':2.2}"
# -> test_final.png (render -> tonefix -> outlines -> hair lines -> eyes)
```

To rebuild the forearm thumbnail from the saved passes only (no Blender needed), see [`shots/forearm_thumbnail.md`](shots/forearm_thumbnail.md).

The model path defaults to `../model/ecorche.glb` relative to `pipeline/`; set `ECORCHE_GLB` to override.

## Licence

- Code (`pipeline/`, `research/*.py`, `character-2d/*.py`): MIT.
- The model and anything rendered from its meshes (`model/`, `renders/`, `character-2d/*.png`): **CC BY-SA 4.0**, because it derives from Écorché, BodyParts3D and Z-Anatomy.

Credit line: *Écorché (github.com/Charleeh/ecorche), CC BY-SA 4.0. Based on BodyParts3D, © The Database Center for Life Science, CC BY 4.0, and Z-Anatomy by Gauthier Kervyn, CC BY-SA 4.0.* See [`LICENSE.md`](LICENSE.md).
