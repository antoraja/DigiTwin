using UnityEngine;
using UnityEngine.UI;

namespace DigiTwin.Capture
{
    /// <summary>
    /// Optional on-screen pacing guide for SubjectRotate mode: tells the subject roughly
    /// how fast to turn so a full rotation lines up with a reasonable frame count. Purely
    /// a UX aid — does not affect what FrameCaptureController actually captures.
    /// </summary>
    public class SubjectRotationGuide : MonoBehaviour
    {
        [SerializeField] private FrameCaptureController _captureController;
        [SerializeField] private Slider _progressSlider;
        [SerializeField] private Text _instructionText;

        [Tooltip("How long a full 360-degree subject rotation should take, in seconds.")]
        [SerializeField] private float _suggestedRotationDurationSeconds = 30f;

        private float _sessionStartRealtime;
        private bool _running;

        private void OnEnable()
        {
            if (_captureController != null)
            {
                _captureController.SessionStarted += OnSessionStarted;
                _captureController.SessionEnded += OnSessionEnded;
            }
        }

        private void OnDisable()
        {
            if (_captureController != null)
            {
                _captureController.SessionStarted -= OnSessionStarted;
                _captureController.SessionEnded -= OnSessionEnded;
            }
        }

        private void OnSessionStarted(string sessionId)
        {
            if (_captureController.Mode != CaptureMode.SubjectRotate)
            {
                gameObject.SetActive(false);
                return;
            }

            _sessionStartRealtime = Time.realtimeSinceStartup;
            _running = true;
            if (_instructionText != null)
            {
                _instructionText.text = "Ask the subject to rotate slowly and steadily.";
            }
        }

        private void OnSessionEnded(string sessionDir)
        {
            _running = false;
            if (_progressSlider != null)
            {
                _progressSlider.value = 0f;
            }
        }

        private void Update()
        {
            if (!_running || _progressSlider == null)
            {
                return;
            }

            var elapsed = Time.realtimeSinceStartup - _sessionStartRealtime;
            var progress = Mathf.Repeat(elapsed / _suggestedRotationDurationSeconds, 1f);
            _progressSlider.value = progress;
        }
    }
}
