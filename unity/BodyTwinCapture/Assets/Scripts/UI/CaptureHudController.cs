using DigiTwin.Capture;
using UnityEngine;
using UnityEngine.UI;

namespace DigiTwin.UI
{
    /// <summary>
    /// Minimal on-device HUD: shows mode, frame count, and a start/stop button. Attach to
    /// a Canvas and wire up the references in the Inspector.
    /// </summary>
    public class CaptureHudController : MonoBehaviour
    {
        [SerializeField] private FrameCaptureController _captureController;
        [SerializeField] private Text _statusText;
        [SerializeField] private Text _frameCountText;
        [SerializeField] private Button _startStopButton;
        [SerializeField] private Text _startStopButtonLabel;

        private void OnEnable()
        {
            _captureController.SessionStarted += OnSessionStarted;
            _captureController.SessionEnded += OnSessionEnded;
            _captureController.FrameCaptured += OnFrameCaptured;
            _startStopButton.onClick.AddListener(OnStartStopClicked);

            RefreshButtonLabel();
        }

        private void OnDisable()
        {
            _captureController.SessionStarted -= OnSessionStarted;
            _captureController.SessionEnded -= OnSessionEnded;
            _captureController.FrameCaptured -= OnFrameCaptured;
            _startStopButton.onClick.RemoveListener(OnStartStopClicked);
        }

        private void OnStartStopClicked()
        {
            if (_captureController.IsCapturing)
            {
                _captureController.StopSession();
            }
            else
            {
                _captureController.StartSession();
            }
            RefreshButtonLabel();
        }

        private void OnSessionStarted(string sessionId)
        {
            _statusText.text = $"Recording — {_captureController.Mode} — {sessionId}";
            RefreshButtonLabel();
        }

        private void OnSessionEnded(string sessionDir)
        {
            _statusText.text = $"Saved to {sessionDir}";
            RefreshButtonLabel();
        }

        private void OnFrameCaptured(int frameCount)
        {
            _frameCountText.text = $"Frames: {frameCount}";
        }

        private void RefreshButtonLabel()
        {
            _startStopButtonLabel.text = _captureController.IsCapturing ? "Stop" : "Start";
        }
    }
}
