# BodyTwin

A personal "digital twin" wellness app: scan your body with a Meta Quest 3, build a
parametric 3D avatar, and (eventually) visualize your own health-report data on it.
See [`docs/architecture-vision.md`](docs/architecture-vision.md) for the full long-term
product vision — multi-agent backend, organ visualization, digestion simulation, body-age
score, avatar evolution over time.

**This repo implements Phase 1 (body scanning capture) plus a functional multi-user data
layer built ahead of the agents that will use it.** Reconstruction, the avatar, organ
visualization, and all agent *logic* are not built yet. See
[`docs/phase1-status.md`](docs/phase1-status.md) for exactly what's built, what's stubbed,
and what hardware/data is still missing.

## Repo layout

```
docs/                     Product vision, phase status, setup guides, test checklist
unity/BodyTwinCapture/    Unity/Quest 3 capture app — C# scripts + package manifest
                          (not a full checked-in Unity project — see its README)
tools/adb/                Scripts for ADB-over-wifi frame pulling during capture
tools/validate_session.py Sanity-checks a pulled capture session on the processing laptop
agents/src/digitwin_data/   Multi-user data layer — functional (users, health reports,
                             meal logs w/ photo+video upload, digestion results, body-age
                             scores). Tech-agnostic interfaces + a SQLAlchemy backend.
agents/src/digitwin_agents/ Skeleton for the future multi-agent backend (interfaces
                             only — no agent logic implemented yet)
agents/schemas/              JSON Schema contracts shared by both of the above
```

## Phase 1 quickstart

1. Read [`unity/BodyTwinCapture/README.md`](unity/BodyTwinCapture/README.md) to set up the
   Unity project and copy in the capture scripts.
2. Read [`docs/adb-over-wifi-setup.md`](docs/adb-over-wifi-setup.md) to wire up wireless ADB
   between the headset and your second (processing) laptop.
3. Capture a session on-device, then run through
   [`docs/manual-test-checklist.md`](docs/manual-test-checklist.md) before trusting the data
   for reconstruction.

## Hardware assumptions (flagged, not verified by this repo)

- A Meta Quest 3 (Passthrough Camera API is Quest 3 / 3S only) with Developer Mode enabled.
- Two laptops: one drives the Unity/capture side, one is available for heavier processing
  later (photogrammetry/NeRF training). **Which laptop has a usable discrete GPU/CUDA is
  not yet confirmed** — check before assuming either machine can run Nerfstudio training.
- No real health-report export format has been provided yet, so the Health Interpreter
  agent and its schema are placeholders (see `agents/README.md`).
