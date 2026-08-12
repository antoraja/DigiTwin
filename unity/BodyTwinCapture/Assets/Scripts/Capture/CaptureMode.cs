namespace DigiTwin.Capture
{
    /// <summary>
    /// How the headset moves relative to the subject during a capture session.
    /// </summary>
    public enum CaptureMode
    {
        /// <summary>Operator wears the headset and walks around a stationary subject.</summary>
        OperatorWalk,

        /// <summary>Headset stays still (e.g. on a tripod); the subject rotates in place.</summary>
        SubjectRotate
    }
}
