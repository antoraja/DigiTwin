using System;
using UnityEngine;

namespace DigiTwin.Capture
{
    /// <summary>
    /// Drives a capture session: decides when to grab a frame (mode-dependent), pulls it
    /// from the configured camera/depth sources, and hands it to NerfstudioFrameWriter.
    /// Talks to sources only through ICameraFrameSource/IDepthFrameSource — see those
    /// files for why.
    /// </summary>
    public class FrameCaptureController : MonoBehaviour
    {
        [SerializeField] private CaptureSessionConfig _config;

        [Tooltip("Component implementing ICameraFrameSource, e.g. MetaPassthroughCameraSource.")]
        [SerializeField] private MonoBehaviour _cameraSourceBehaviour;

        [Tooltip("Component implementing IDepthFrameSource, e.g. MetaEnvironmentDepthSource. Optional if config.captureDepth is false.")]
        [SerializeField] private MonoBehaviour _depthSourceBehaviour;

        [SerializeField] private string _outputRootRelativeToPersistentData = "CaptureSessions";

        public event Action<int> FrameCaptured;
        public event Action<string> SessionStarted;
        public event Action<string> SessionEnded;

        private ICameraFrameSource _cameraSource;
        private IDepthFrameSource _depthSource;
        private NerfstudioFrameWriter _writer;
        private CaptureSessionMetadata _metadata;

        private bool _isCapturing;
        private int _frameIndex;
        private int _droppedFrameCount;
        private Pose _lastCapturedPose;
        private float _lastCaptureRealtime;
        private string _sessionDir;

        public bool IsCapturing => _isCapturing;
        public int FrameCount => _frameIndex;
        public CaptureMode Mode => _config.mode;

        private void Awake()
        {
            _cameraSource = _cameraSourceBehaviour as ICameraFrameSource;
            _depthSource = _depthSourceBehaviour as IDepthFrameSource;

            if (_cameraSource == null)
            {
                Debug.LogError("DigiTwin: assigned camera source behaviour does not implement ICameraFrameSource.");
            }
            if (_config.captureDepth && _depthSource == null)
            {
                Debug.LogWarning("DigiTwin: config.captureDepth is true but no valid depth source is assigned. Depth will be skipped.");
            }
        }

        public void StartSession()
        {
            if (_isCapturing)
            {
                Debug.LogWarning("DigiTwin: StartSession called while a session is already running.");
                return;
            }

            var sessionId = $"session_{DateTime.UtcNow:yyyyMMdd_HHmmss}";
            var rootPath = System.IO.Path.Combine(Application.persistentDataPath, _outputRootRelativeToPersistentData);

            _cameraSource.StartCapture();
            if (_config.captureDepth)
            {
                _depthSource?.StartCapture();
            }

            _writer = new NerfstudioFrameWriter(_config.jpegQuality);
            _sessionDir = _writer.BeginSession(sessionId, rootPath, _cameraSource.Intrinsics);

            _metadata = new CaptureSessionMetadata
            {
                sessionId = sessionId,
                captureMode = _config.mode.ToString(),
                deviceModel = SystemInfo.deviceModel,
                appVersion = Application.version,
                startedAtUtc = DateTime.UtcNow.ToString("o"),
                depthCaptured = _config.captureDepth
            };

            _frameIndex = 0;
            _droppedFrameCount = 0;
            _lastCaptureRealtime = -999f;
            _lastCapturedPose = default;
            _isCapturing = true;

            SessionStarted?.Invoke(sessionId);
        }

        public async void StopSession()
        {
            if (!_isCapturing)
            {
                return;
            }

            _isCapturing = false;
            _cameraSource.StopCapture();
            _depthSource?.StopCapture();

            _metadata.frameCount = _frameIndex;
            _metadata.droppedFrameCount = _droppedFrameCount;
            _metadata.endedAtUtc = DateTime.UtcNow.ToString("o");

            await _writer.EndSessionAsync();
            _writer.WriteSessionMetadata(_metadata);

            SessionEnded?.Invoke(_sessionDir);
        }

        private void Update()
        {
            if (!_isCapturing || _cameraSource == null)
            {
                return;
            }

            if (_frameIndex >= _config.maxFramesPerSession)
            {
                StopSession();
                return;
            }

            if (Time.realtimeSinceStartup - _lastCaptureRealtime < _config.minFrameIntervalSeconds)
            {
                return;
            }

            if (!_cameraSource.IsReady || !_cameraSource.TryGetLatestFrame(out var colorFrame))
            {
                return;
            }

            if (!ShouldCaptureThisFrame(colorFrame.WorldPose))
            {
                return;
            }

            CapturedDepthFrame? depthFrame = null;
            if (_config.captureDepth && _depthSource != null && _depthSource.IsReady &&
                _depthSource.TryGetLatestFrame(out var depth))
            {
                depthFrame = depth;
            }

            _writer.WriteFrame(_frameIndex, colorFrame, depthFrame);

            _lastCapturedPose = colorFrame.WorldPose;
            _lastCaptureRealtime = Time.realtimeSinceStartup;
            _frameIndex++;

            FrameCaptured?.Invoke(_frameIndex);
        }

        private bool ShouldCaptureThisFrame(Pose currentPose)
        {
            if (_frameIndex == 0)
            {
                return true;
            }

            switch (_config.mode)
            {
                case CaptureMode.SubjectRotate:
                    return Time.realtimeSinceStartup - _lastCaptureRealtime >= _config.subjectRotateIntervalSeconds;

                case CaptureMode.OperatorWalk:
                default:
                    var translated = Vector3.Distance(currentPose.position, _lastCapturedPose.position);
                    var rotated = Quaternion.Angle(currentPose.rotation, _lastCapturedPose.rotation);
                    return translated >= _config.minTranslationMeters || rotated >= _config.minRotationDegrees;
            }
        }
    }
}
