# Phase 1 status — body scanning

Goal: get body scanning working end-to-end (capture → frames on disk in a
reconstruction-ready format) before touching agent logic or organ visualization.

## What's built

- Unity capture scripts (`unity/BodyTwinCapture/Assets/Scripts/Capture/`) covering both
  capture modes (operator walks around a stationary subject; subject rotates in place
  while the headset stays still), RGB frame capture via the Passthrough Camera API,
  best-effort depth capture via the Environment Depth API, and on-device writing of a
  Nerfstudio-compatible `transforms.json` + image/depth sequence.
- ADB-over-wifi setup docs and two helper scripts so a second machine can pull frames off
  the headset in real time during capture.
- A manual on-device test checklist plus a small Python validator
  (`tools/validate_session.py`) to sanity-check a pulled session before trusting it for
  reconstruction.
- An empty skeleton for the future multi-agent backend (`agents/src/digitwin_agents/`) —
  interfaces only, no logic.
- **A functional, multi-user data layer** (`agents/src/digitwin_data/`) — domain models
  and repository interfaces are tech-agnostic; a SQLAlchemy backend implements them
  (works with SQLite/Postgres/MySQL via connection string alone). Covers users, key
  parameter history, health reports, body scan sessions, workout logs, meal logs (with
  photo/video upload references), digestion simulation results, and body-age scores.
  Verified end-to-end against SQLite in `agents/tests/smoke_test_data_layer.py`,
  including per-user data isolation. This was built ahead of the agents that will use
  it, since it needed no hardware and no undecided reference data to be real.

## What's explicitly NOT built yet

- Mesh reconstruction / NeRF training itself (Nerfstudio runs *on* the output of this
  phase, not in this repo).
- Avatar rigging, organ visualization, digestion simulation, body-age score
  **computation** (the tables to store results exist; nothing computes real values).
- Any agent logic — `agents/src/digitwin_agents/*.py` are stubs that raise
  `NotImplementedError`.
- **Food recognition from photo/video.** `MealLog` can store an uploaded image/video
  reference and has a `recognition_status` field, but no model identifies what's in it —
  food items must be entered manually. See `agents/src/digitwin_data/README.md`.
- Authentication — `User` is an identity record only, not a login system.

## Flagged gaps — hardware or data this plan needs but doesn't have yet

1. **Meta XR SDK API surface is a moving target.** As of writing, Meta shipped the
   Passthrough Camera API publicly in SDK v76 (via `WebCamTextureManager` +
   `PassthroughCameraUtils`), then began migrating samples to a newer MRUK
   `PassthroughCameraAccess` component in v81+. The capture scripts isolate all
   Meta-specific calls behind `ICameraFrameSource` / `IDepthFrameSource` interfaces for
   exactly this reason — **you will need to verify the concrete binding
   (`MetaPassthroughCameraSource.cs`) compiles against whatever SDK version you actually
   install**, and adjust method/class names if Meta has renamed things again by the time
   you set this up.
2. **No calibrated metric depth sensor is exposed to third-party Quest 3 apps.** The
   Environment Depth API gives per-frame *scene* depth meant for occlusion, not a
   calibrated depth camera. Depth is captured as a best-effort auxiliary channel; the
   primary reconstruction input is RGB + on-device pose (which Nerfstudio/NeRF pipelines
   are designed to work from directly).
3. **Two-laptop GPU split is unconfirmed.** The plan assumes one laptop drives Unity/
   capture and the other handles heavier processing (Nerfstudio training), but *which
   laptop has a usable discrete GPU/CUDA has not been checked*. Run
   `nvidia-smi` (or `python -c "import torch; print(torch.cuda.is_available())"` if
   PyTorch is already installed) on both machines before assuming either can train.
4. **No real Quest 3 device has been used to test any of this code.** Everything here is
   written against Meta's public docs/sample naming and needs on-device verification —
   that's exactly what `docs/manual-test-checklist.md` is for.
5. **Health-report format, digestion transit times, body-age formula** — all deferred to
   later phases and explicitly out of scope right now; see
   `docs/architecture-vision.md`'s open questions.
6. **Food recognition tech is undecided.** The data layer has a place to put the result
   (`MealLog.recognition_status` / `food_items`), but nothing has been chosen for
   actually identifying food from an uploaded photo/video — no model, no API, no
   on-device vs. cloud decision. Food items are manually entered until this exists.
7. **Production database engine is unpicked.** `digitwin_data`'s SQLAlchemy backend
   defaults to a local SQLite file, which is fine for development but not a production
   multi-user decision — pick and confirm (e.g. Postgres) before this app has real
   users, and set `DATABASE_URL` accordingly rather than assuming the default.
