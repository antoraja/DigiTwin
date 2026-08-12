using UnityEngine;

// PassthroughCameraSamples ships with the Meta XR Core SDK sample content /
// oculus-samples/Unity-PassthroughCameraApiSamples. Adjust this using-directive if your
// installed SDK version namespaces it differently.
using PassthroughCameraSamples;

namespace DigiTwin.Capture
{
    /// <summary>
    /// ICameraFrameSource implementation backed by Meta's Passthrough Camera API
    /// (public since Meta XR SDK v76). Requires a WebCamTextureManager component in the
    /// scene (drag in the WebCamTextureManagerPrefab from the Meta sample, or add the
    /// component manually) referencing this same camera eye.
    ///
    /// VERIFY BEFORE TRUSTING THIS FILE: Meta has already started migrating this sample
    /// from WebCamTextureManager/PassthroughCameraUtils (v76) to MRUK's
    /// PassthroughCameraAccess component (v81+). If your installed SDK is v81+, replace
    /// the body of this class with calls into PassthroughCameraAccess instead — the
    /// ICameraFrameSource contract (StartCapture/StopCapture/TryGetLatestFrame) does not
    /// need to change, only this one file. See unity/BodyTwinCapture/README.md.
    /// </summary>
    [RequireComponent(typeof(WebCamTextureManager))]
    public class MetaPassthroughCameraSource : MonoBehaviour, ICameraFrameSource
    {
        [SerializeField] private WebCamTextureManager _webCamTextureManager;
        [SerializeField] private PassthroughCameraEye _eye = PassthroughCameraEye.Left;

        private Texture2D _readbackTexture;
        private bool _capturing;

        public bool IsReady =>
            _capturing &&
            _webCamTextureManager != null &&
            _webCamTextureManager.WebCamTexture != null &&
            _webCamTextureManager.WebCamTexture.didUpdateThisFrame;

        public CameraIntrinsics Intrinsics
        {
            get
            {
                var raw = PassthroughCameraUtils.GetCameraIntrinsics(_eye);
                return new CameraIntrinsics
                {
                    FocalLengthX = raw.FocalLength.x,
                    FocalLengthY = raw.FocalLength.y,
                    PrincipalPointX = raw.PrincipalPoint.x,
                    PrincipalPointY = raw.PrincipalPoint.y,
                    WidthPixels = raw.Resolution.x,
                    HeightPixels = raw.Resolution.y
                };
            }
        }

        private void Awake()
        {
            if (_webCamTextureManager == null)
            {
                _webCamTextureManager = GetComponent<WebCamTextureManager>();
            }
        }

        public void StartCapture()
        {
            _webCamTextureManager.Eye = _eye;
            _capturing = true;
        }

        public void StopCapture()
        {
            _capturing = false;
        }

        public bool TryGetLatestFrame(out CapturedColorFrame frame)
        {
            frame = default;

            if (!IsReady)
            {
                return false;
            }

            var webCamTexture = _webCamTextureManager.WebCamTexture;

            if (_readbackTexture == null ||
                _readbackTexture.width != webCamTexture.width ||
                _readbackTexture.height != webCamTexture.height)
            {
                _readbackTexture = new Texture2D(webCamTexture.width, webCamTexture.height, TextureFormat.RGB24, false);
            }

            _readbackTexture.SetPixels32(webCamTexture.GetPixels32());
            _readbackTexture.Apply(false);

            frame = new CapturedColorFrame
            {
                Pixels = _readbackTexture,
                WorldPose = PassthroughCameraUtils.GetCameraPoseInWorld(_eye),
                TimestampNs = System.DateTime.UtcNow.Ticks * 100L
            };
            return true;
        }
    }
}
