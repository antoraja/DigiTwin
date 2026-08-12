using UnityEngine;

namespace DigiTwin.Capture
{
    /// <summary>
    /// Tunable settings for a capture session. Create via
    /// Assets/Create/DigiTwin/Capture Session Config and assign to FrameCaptureController.
    /// </summary>
    [CreateAssetMenu(fileName = "CaptureSessionConfig", menuName = "DigiTwin/Capture Session Config")]
    public class CaptureSessionConfig : ScriptableObject
    {
        [Header("Mode")]
        public CaptureMode mode = CaptureMode.OperatorWalk;

        [Header("Operator-walk sampling")]
        [Tooltip("Minimum headset translation (meters) since the last captured frame before capturing again.")]
        public float minTranslationMeters = 0.05f;

        [Tooltip("Minimum headset rotation (degrees) since the last captured frame before capturing again.")]
        public float minRotationDegrees = 5f;

        [Header("Subject-rotate sampling")]
        [Tooltip("Fixed time between frames (seconds) when the headset is stationary and the subject is rotating.")]
        public float subjectRotateIntervalSeconds = 0.5f;

        [Header("Safety caps")]
        [Tooltip("Hard ceiling on frames per session, regardless of mode, to bound disk usage.")]
        public int maxFramesPerSession = 1500;

        [Tooltip("Minimum time between frames (seconds) even if translation/rotation thresholds are exceeded, to avoid saturating disk I/O.")]
        public float minFrameIntervalSeconds = 0.1f;

        [Header("Depth")]
        public bool captureDepth = true;

        [Header("Image encoding")]
        [Range(1, 100)]
        public int jpegQuality = 90;
    }
}
