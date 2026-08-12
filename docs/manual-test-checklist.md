# Manual test checklist — Phase 1 capture

Run this on-device before trusting a capture session enough to feed it into
reconstruction. Structural checks (files present, JSON valid) are covered by
`tools/validate_session.py` — run that first and fix anything it fails on. This
checklist covers everything the script *can't* judge: quality, coverage, and whether
the capture behaved the way you expected.

## Before recording

- [ ] Headset shows the capture HUD with mode, frame count, and a working start/stop
      button (`CaptureHudController` wired up correctly).
- [ ] Camera permission prompt appeared and was granted (`android.permission.CAMERA` +
      `horizonos.permission.HEADSET_CAMERA`) — if capture silently produces zero
      frames, this is the first thing to check.
- [ ] Lighting is even and reasonably bright — passthrough cameras degrade fast in low
      light, and dark/noisy frames will hurt reconstruction more than almost anything
      else.
- [ ] Subject is wearing non-reflective, non-uniform-color clothing if possible (solid
      single-color clothing gives photogrammetry pipelines very little texture to match
      between frames).
- [ ] Correct capture mode is selected for the plan (`OperatorWalk` vs
      `SubjectRotate`).

## During recording

- [ ] Frame counter increases steadily on the HUD (not stuck, not skyrocketing every
      frame — should roughly track `minFrameIntervalSeconds` /
      `subjectRotateIntervalSeconds`).
- [ ] **OperatorWalk**: walk a full loop around the subject at roughly constant
      distance (~1–1.5 m), covering low/mid/high camera heights across at least two
      passes if possible. Avoid fast sweeps — motion blur ruins individual frames even
      if the pose is captured correctly.
- [ ] **SubjectRotate**: confirm the subject rotates smoothly and completes at least
      one full 360° turn; use `SubjectRotationGuide`'s progress indicator to pace it.
- [ ] No large gaps where the subject leaves the frame or is occluded.
- [ ] Session stayed under `maxFramesPerSession` without hitting the cap mid-loop (if
      it did, either raise the cap or shorten the walk/rotation).

## Immediately after stopping

- [ ] HUD shows "Saved to ..." with a session directory path.
- [ ] Pull the session with `tools/adb/pull-capture-session.sh` and confirm the local
      frame count matches what the HUD reported during capture.
- [ ] Run `python3 tools/validate_session.py <session-dir>` — must print `PASS`. If it
      doesn't, fix the flagged issue before doing anything else below.

## Data quality spot-check

- [ ] Open 5–10 images spread across the session (start, middle, end) and confirm:
  - subject is in frame, in focus, not badly motion-blurred
  - consistent exposure (no frames wildly darker/brighter than neighbors)
- [ ] If depth capture was enabled, open a couple of `depth/*.png` files (e.g. with a
      16-bit-aware viewer, or `python3 -c "from PIL import Image; Image.open('depth/frame_00001.png').show()"`)
      and confirm they aren't uniformly black/white (that usually means the depth
      source never produced a real frame — check `MetaEnvironmentDepthSource` logs).
- [ ] Check `validate_session.py`'s printed average frame-to-frame translation: for
      `OperatorWalk` this should roughly match `minTranslationMeters`; for
      `SubjectRotate` it should be small and fairly consistent (camera barely moves).
- [ ] Eyeball camera coverage: plot or mentally trace the `transform_matrix` positions
      from `transforms.json` — for `OperatorWalk` they should form a rough ring/arc
      around the subject; for `SubjectRotate` they should cluster near one point. If
      they look scattered or degenerate (all identical, or a straight line), the pose
      conversion in `NerfstudioFrameWriter.UnityPoseToNerfstudioMatrix` may be wrong —
      **do not proceed to reconstruction** until this looks right, since it silently
      corrupts every downstream result.

## Before handing off to the processing laptop

- [ ] Confirm the processing laptop actually has a usable GPU for Nerfstudio training
      (`nvidia-smi`, or `python -c "import torch; print(torch.cuda.is_available())"`)
      — don't assume, see `docs/phase1-status.md`.
- [ ] Session folder is fully synced (re-run `pull-capture-session.sh` once more after
      stopping capture to catch the last few frames written after the last poll).
