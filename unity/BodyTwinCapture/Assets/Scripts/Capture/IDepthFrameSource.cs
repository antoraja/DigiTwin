using UnityEngine;

namespace DigiTwin.Capture
{
    /// <summary>
    /// A single captured depth frame. Values are best-effort scene depth from Quest 3's
    /// Environment Depth API (occlusion-oriented), not a calibrated metric depth sensor —
    /// see docs/phase1-status.md. Treat as an auxiliary channel, not a primary
    /// reconstruction input.
    /// </summary>
    public struct CapturedDepthFrame
    {
        /// <summary>Single-channel float depth in meters, one value per pixel, row-major.</summary>
        public float[] DepthMeters;
        public int WidthPixels;
        public int HeightPixels;
        public long TimestampNs;
    }

    /// <summary>
    /// Abstraction over "wherever depth frames come from." See ICameraFrameSource for why
    /// this indirection exists. Implementations may legitimately have no data available
    /// for a given frame (e.g. depth not yet warmed up) — callers must handle false
    /// returns as "skip depth for this frame," not as an error.
    /// </summary>
    public interface IDepthFrameSource
    {
        bool IsReady { get; }

        void StartCapture();
        void StopCapture();

        bool TryGetLatestFrame(out CapturedDepthFrame frame);
    }
}
