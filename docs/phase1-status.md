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
- An empty skeleton for the future multi-agent backend (`agents/`) — interfaces and JSON
  schemas only, no logic.

## What's explicitly NOT built yet

- Mesh reconstruction / NeRF training itself (Nerfstudio runs *on* the output of this
  phase, not in this repo).
- Avatar rigging, organ visualization, digestion simulation, body-age score.
- Any agent logic — `agents/src/digitwin_agents/*.py` are stubs that raise
  `NotImplementedError`.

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
