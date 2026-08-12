# BodyTwinCapture (Unity / Quest 3)

This folder is **not** a full checked-in Unity project. Unity's `ProjectSettings/`,
`Library/`, and per-asset `.meta` files are Editor-generated and machine/version-specific
— committing them without a real Editor run produces a broken project. Instead this folder
holds the parts that are safe to hand-author and version: C# scripts and the package
manifest. Follow the steps below to turn it into a working project.

## 1. Create the Unity project

- Unity 6000.x LTS (Meta's current recommended baseline for the Passthrough Camera API).
- New project → 3D (URP or Built-in, either works for Phase 1 — we're not rendering
  anything fancy yet) → switch platform to **Android**.

## 2. Install the Meta XR SDK

Via Package Manager, install **Meta XR Core SDK** (v76+ — that's the version the
Passthrough Camera API shipped in; if you're on something newer, see the compatibility
note below) and **Meta XR Interaction SDK** if you want controller/hand input for the
capture trigger. See `Packages/manifest.json` in this folder for the exact package IDs —
merge its `dependencies` block into your generated project's own manifest.

**Compatibility note:** Meta has already migrated the official Passthrough Camera sample
from `WebCamTextureManager` + `PassthroughCameraUtils` (v76) to MRUK's
`PassthroughCameraAccess` component (v81+), and may change it again. All Meta-specific
calls in this repo are isolated behind `ICameraFrameSource` / `IDepthFrameSource`
(`Assets/Scripts/Capture/`). `MetaPassthroughCameraSource.cs` is written against the v76
API because that's what's documented and stable as of this writing — **check your
installed SDK version against Meta's current docs before assuming it compiles as-is**,
and adjust that one file if needed. Nothing else in the capture pipeline should need to
change.

## 3. Copy in the scripts

Copy `Assets/Scripts/` from this folder into your Unity project's `Assets/Scripts/`.

## 4. Player Settings / Android manifest

- Minimum API Level: Android 12L (API 32) or whatever Meta's current Quest 3 minimum is.
- Add to `Assets/Plugins/Android/AndroidManifest.xml`:
  ```xml
  <uses-permission android:name="android.permission.CAMERA" />
  <uses-permission android:name="horizonos.permission.HEADSET_CAMERA" />
  <uses-feature android:name="oculus.software.overlay_keyboard" android:required="false" />
  ```
- Enable Passthrough support in the OVR Manager / Meta XR project setup tool (the Meta XR
  SDK ships a "Project Setup Tool" window that will flag missing requirements — run it
  and fix everything it lists).

## 5. Scene setup

Create a scene with:

- An `OVRCameraRig` (or Meta's Building Block equivalent) for head tracking.
- An empty GameObject with `FrameCaptureController`, `CaptureSessionConfig`,
  `MetaPassthroughCameraSource`, and `MetaEnvironmentDepthSource` attached (see script
  headers for required references to wire up in the Inspector).
- A world-space or overlay Canvas with `CaptureHudController` for on-device status
  (mode, frame count, storage remaining, start/stop).
- If using Subject-Rotate mode, optionally add `SubjectRotationGuide` for an on-screen
  rotation-speed guide.

## Script index

| Script | Purpose |
|---|---|
| `Capture/CaptureMode.cs` | `OperatorWalk` vs `SubjectRotate` enum |
| `Capture/CaptureSessionConfig.cs` | Tunable capture settings (ScriptableObject) |
| `Capture/ICameraFrameSource.cs` | RGB frame source abstraction |
| `Capture/MetaPassthroughCameraSource.cs` | Meta Passthrough Camera API binding |
| `Capture/IDepthFrameSource.cs` | Depth frame source abstraction |
| `Capture/MetaEnvironmentDepthSource.cs` | Meta Environment Depth API binding |
| `Capture/FrameCaptureController.cs` | Capture loop, triggering logic for both modes |
| `Capture/NerfstudioFrameWriter.cs` | Writes frames + `transforms.json` to disk |
| `Capture/CaptureSessionMetadata.cs` | Session bookkeeping, written as `session_metadata.json` |
| `Capture/SubjectRotationGuide.cs` | Optional on-screen rotation pacing guide |
| `UI/CaptureHudController.cs` | Minimal on-device HUD |

## Output format

Each session writes to
`Application.persistentDataPath/CaptureSessions/<session_id>/`:

```
transforms.json       Nerfstudio-compatible camera intrinsics + per-frame poses
images/frame_00001.jpg ...
depth/frame_00001.png  16-bit PNG, best-effort scene depth (see phase1-status.md)
session_metadata.json  mode, device, timestamps, frame count, notes
```

`transforms.json` follows Nerfstudio's "poses known" schema (`fl_x`, `fl_y`, `cx`, `cy`,
`w`, `h`, and a `frames` array of `{file_path, transform_matrix}`), so
`ns-process-data images --skip-colmap` (or an equivalent direct load) can consume it
without running COLMAP, since we already have on-device pose per frame. If a session
turns out to have unreliable pose data, fall back to `ns-process-data images` on the raw
`images/` folder and let COLMAP re-solve poses from scratch.
