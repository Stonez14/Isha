# How the loop is built

`scripts/render.py` draws every frame in Python (Pillow + OpenCV) and pipes it to ffmpeg. Each scene becomes its own MP4,
and `scripts/build_loop.sh` joins them into `build/isha-winter-loop.mp4` (the `build/` folder isn't committed; finished
versions are copied to `output/`).

```bash
pip install pillow numpy scipy opencv-python   # plus ffmpeg, and the Crimson Text + Montserrat fonts
bash scripts/build_loop.sh                      # full loop
bash scripts/build_loop.sh sieve                # same loop, with the sieve close-up as scene 4
python3 scripts/render.py stills                # quick preview stills
```

Font paths are set near the top of `render.py` (`FD`, `SERIF`, `SANS`); change them if the fonts live elsewhere.

## Scene types (keys in the `SCENES` / `ALT` dicts)
- `video` + `start`/`speed`/`dur`: a plain clip, cover-fitted to 1080×1920.
- `video` + `obj` + `S`: a clip scaled by `S`, with the source point `obj` placed at the screen's focus point (540, 800).
- `video` + `stab=True`: a stabilised clip. It needs a prepared (interpolated) file and a tracking file (below).
- `image` + `obj` + `scale=(a, b)`: a photo held centred on `obj`, zooming slowly at a constant rate from a to b.
- `image` + `obj_pan=((x1, y1), (x2, y2))` + `S`: a photo panning at constant speed between two centre points.
- `image` + `pan=(x1, x2)`: a full-height photo panning horizontally at constant speed (source-pixel centres).
- Any gap at the frame edges is filled with a soft blur, which sits under the text panel.

## Stabilising new handheld footage
1. Pick the steadiest 2–4 seconds. Interpolate it for smooth slow motion, e.g. 60fps played at 30 for half speed:
   `ffmpeg -ss START -t LEN -i in.mp4 -an -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -c:v libx264 -crf 14 prepared.mp4`
2. Track the subject: `python3 scripts/track.py prepared.mp4 tracking/name.json X0,Y0,X1,Y1`
   The box is a rigid part of the subject in the first frame (e.g. the cup body), in source pixels.
3. Add a scene with `stab=True`, `stab_src`, `track`, `c0` (the point to lock), `S` (scale) and `target` (where it sits on screen).
   The renderer pins the subject using the track, then a second pass measures any leftover drift in `resid_roi` and cancels it.
