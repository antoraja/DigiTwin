using System.Collections.Generic;
using Meta.XR.EnvironmentDepth;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.XR;

namespace DigiTwin.Capture
{
    /// <summary>
    /// IDepthFrameSource implementation backed by Meta's Environment Depth API
    /// (Quest 3 only, requires Passthrough enabled). This is occlusion-oriented scene
    /// depth, not a calibrated metric depth sensor — see docs/phase1-status.md. Treat as
    /// a best-effort auxiliary channel; RGB + pose is the primary reconstruction input.
    ///
    /// VERIFY BEFORE TRUSTING THIS FILE: the depth texture's exact GPU format (this
    /// assumes a single-channel float texture readable via AsyncGPUReadback&lt;float&gt;)
    /// and the exact method name for fetching the current depth texture ID both depend
    /// on your installed Meta XR Core SDK version. Log
    /// <c>depthTexture.graphicsFormat</c> once on-device and confirm it matches the
    /// AsyncGPUReadback type below before relying on captured values; adjust if not.
    /// </summary>
    [RequireComponent(typeof(EnvironmentDepthManager))]
    public class MetaEnvironmentDepthSource : MonoBehaviour, IDepthFrameSource
    {
        [SerializeField] private EnvironmentDepthManager _depthManager;

        private XRDisplaySubsystem _displaySubsystem;
        private CapturedDepthFrame? _latestFrame;
        private bool _readbackInFlight;
        private bool _capturing;

        public bool IsReady => _capturing && _latestFrame.HasValue;

        private void Awake()
        {
            if (_depthManager == null)
            {
                _depthManager = GetComponent<EnvironmentDepthManager>();
            }
        }

        private void Start()
        {
            var subsystems = new List<XRDisplaySubsystem>();
            SubsystemManager.GetSubsystems(subsystems);
            if (subsystems.Count > 0)
            {
                _displaySubsystem = subsystems[0];
            }
        }

        public void StartCapture()
        {
            _depthManager.enabled = true;
            _capturing = true;
        }

        public void StopCapture()
        {
            _capturing = false;
        }

        private void Update()
        {
            if (!_capturing || _readbackInFlight || _displaySubsystem == null)
            {
                return;
            }

            if (!_depthManager.GetDepthTextureId(out int textureId))
            {
                return; // No depth frame ready yet this frame — not an error, just skip.
            }

            var depthTexture = _displaySubsystem.GetRenderTexture((uint)textureId);
            if (depthTexture == null)
            {
                return;
            }

            _readbackInFlight = true;
            var width = depthTexture.width;
            var height = depthTexture.height;
            AsyncGPUReadback.Request(depthTexture, 0, request => OnReadbackComplete(request, width, height));
        }

        private void OnReadbackComplete(AsyncGPUReadbackRequest request, int width, int height)
        {
            _readbackInFlight = false;

            if (request.hasError)
            {
                Debug.LogWarning("DigiTwin: depth GPU readback failed for this frame, skipping.");
                return;
            }

            var raw = request.GetData<float>();
            var depthMeters = new float[raw.Length];
            raw.CopyTo(depthMeters);

            _latestFrame = new CapturedDepthFrame
            {
                DepthMeters = depthMeters,
                WidthPixels = width,
                HeightPixels = height,
                TimestampNs = System.DateTime.UtcNow.Ticks * 100L
            };
        }

        public bool TryGetLatestFrame(out CapturedDepthFrame frame)
        {
            if (!_latestFrame.HasValue)
            {
                frame = default;
                return false;
            }

            frame = _latestFrame.Value;
            _latestFrame = null; // consumed
            return true;
        }
    }
}
