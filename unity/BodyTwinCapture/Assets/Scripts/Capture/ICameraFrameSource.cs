using UnityEngine;

namespace DigiTwin.Capture
{
    /// <summary>
    /// Pinhole camera intrinsics for a captured frame, in pixels, matching Nerfstudio's
    /// transforms.json convention (fl_x, fl_y, cx, cy, w, h).
    /// </summary>
    public struct CameraIntrinsics
    {
        public float FocalLengthX;
        public float FocalLengthY;
        public float PrincipalPointX;
        public float PrincipalPointY;
        public int WidthPixels;
        public int HeightPixels;
    }

    /// <summary>
    /// A single captured RGB frame plus the world-space pose of the camera at capture time.
    /// </summary>
    public struct CapturedColorFrame
    {
        public Texture2D Pixels;
        public Pose WorldPose;
        public long TimestampNs;
    }

    /// <summary>
    /// Abstraction over "wherever RGB frames come from," so the capture loop
    /// (FrameCaptureController) never talks to Meta-specific APIs directly. This is the
    /// seam to re-implement if Meta's Passthrough Camera API surface changes again —
    /// see MetaPassthroughCameraSource.cs and unity/BodyTwinCapture/README.md.
    /// </summary>
    public interface ICameraFrameSource
    {
        bool IsReady { get; }
        CameraIntrinsics Intrinsics { get; }

        void StartCapture();
        void StopCapture();

        /// <summary>
        /// Returns true and fills <paramref name="frame"/> if a new frame is available
        /// since the last call. Does not block.
        /// </summary>
        bool TryGetLatestFrame(out CapturedColorFrame frame);
    }
}
