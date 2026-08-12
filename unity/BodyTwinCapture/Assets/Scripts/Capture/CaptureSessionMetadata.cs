using System;

namespace DigiTwin.Capture
{
    /// <summary>
    /// Session-level bookkeeping, serialized to session_metadata.json alongside the
    /// frames. Mirrors agents/schemas/body_scan_result.schema.json loosely — that schema
    /// is the contract the future Tech/Render agent will eventually consume; this class
    /// is just what today's Unity capture code writes to disk.
    /// </summary>
    [Serializable]
    public class CaptureSessionMetadata
    {
        public string sessionId;
        public string captureMode; // CaptureMode.ToString()
        public string deviceModel;
        public string appVersion;
        public string startedAtUtc;
        public string endedAtUtc;
        public int frameCount;
        public int droppedFrameCount;
        public bool depthCaptured;
        public string notes;
    }
}
