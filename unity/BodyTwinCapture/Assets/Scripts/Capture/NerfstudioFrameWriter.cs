using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using Newtonsoft.Json;
using UnityEngine;

namespace DigiTwin.Capture
{
    /// <summary>
    /// Writes a capture session to disk in a Nerfstudio-compatible layout:
    /// &lt;root&gt;/&lt;sessionId&gt;/images/frame_00001.jpg, depth/frame_00001.png,
    /// transforms.json, session_metadata.json.
    ///
    /// transforms.json follows Nerfstudio's "poses known" convention (fl_x/fl_y/cx/cy/w/h
    /// plus a frames[] array of {file_path, transform_matrix}) so a session with reliable
    /// on-device pose can skip COLMAP entirely. Camera poses are converted from Unity's
    /// left-handed, +Z-forward convention to Nerfstudio/OpenGL's right-handed, -Z-forward
    /// convention by negating the Z component of each basis vector and the translation —
    /// verify this on a real session (cameras should form a ring/arc around the subject
    /// when previewed, not overlap or invert) before trusting reconstructions built from it.
    /// </summary>
    public class NerfstudioFrameWriter
    {
        private const string ImagesDirName = "images";
        private const string DepthDirName = "depth";

        // Depth is stored as 16-bit PNG in millimeters, clamped to this range.
        private const float DepthMaxMeters = 10f;

        private readonly int _jpegQuality;
        private readonly List<Task> _pendingWrites = new List<Task>();
        private readonly List<NerfstudioFrameEntry> _frames = new List<NerfstudioFrameEntry>();

        private string _sessionDir;
        private string _imagesDir;
        private string _depthDir;
        private NerfstudioTransforms _transforms;

        public NerfstudioFrameWriter(int jpegQuality)
        {
            _jpegQuality = jpegQuality;
        }

        public string BeginSession(string sessionId, string rootPath, CameraIntrinsics intrinsics)
        {
            _sessionDir = Path.Combine(rootPath, sessionId);
            _imagesDir = Path.Combine(_sessionDir, ImagesDirName);
            _depthDir = Path.Combine(_sessionDir, DepthDirName);

            Directory.CreateDirectory(_imagesDir);
            Directory.CreateDirectory(_depthDir);

            _transforms = new NerfstudioTransforms
            {
                fl_x = intrinsics.FocalLengthX,
                fl_y = intrinsics.FocalLengthY,
                cx = intrinsics.PrincipalPointX,
                cy = intrinsics.PrincipalPointY,
                w = intrinsics.WidthPixels,
                h = intrinsics.HeightPixels
            };
            _frames.Clear();
            _pendingWrites.Clear();

            return _sessionDir;
        }

        /// <summary>
        /// Encodes and queues disk writes for one frame. Must be called from the main
        /// thread (Texture2D access requires it); the actual file I/O runs off-thread.
        /// </summary>
        public void WriteFrame(int frameIndex, CapturedColorFrame colorFrame, CapturedDepthFrame? depthFrame)
        {
            var fileName = $"frame_{frameIndex:D5}";

            var jpgBytes = colorFrame.Pixels.EncodeToJPG(_jpegQuality);
            var imagePath = Path.Combine(_imagesDir, fileName + ".jpg");
            _pendingWrites.Add(Task.Run(() => File.WriteAllBytes(imagePath, jpgBytes)));

            if (depthFrame.HasValue)
            {
                var pngBytes = EncodeDepthToPng16(depthFrame.Value);
                var depthPath = Path.Combine(_depthDir, fileName + ".png");
                _pendingWrites.Add(Task.Run(() => File.WriteAllBytes(depthPath, pngBytes)));
            }

            _frames.Add(new NerfstudioFrameEntry
            {
                file_path = $"{ImagesDirName}/{fileName}.jpg",
                transform_matrix = UnityPoseToNerfstudioMatrix(colorFrame.WorldPose)
            });
        }

        /// <summary>
        /// Waits for all queued disk writes, then flushes transforms.json. Call once at
        /// the end of a session.
        /// </summary>
        public async Task EndSessionAsync()
        {
            await Task.WhenAll(_pendingWrites);
            _pendingWrites.Clear();

            _transforms.frames = _frames;
            var json = JsonConvert.SerializeObject(_transforms, Formatting.Indented);
            await Task.Run(() => File.WriteAllText(Path.Combine(_sessionDir, "transforms.json"), json));
        }

        public void WriteSessionMetadata(CaptureSessionMetadata metadata)
        {
            var json = JsonConvert.SerializeObject(metadata, Formatting.Indented);
            File.WriteAllText(Path.Combine(_sessionDir, "session_metadata.json"), json);
        }

        private static List<List<double>> UnityPoseToNerfstudioMatrix(Pose pose)
        {
            var m = Matrix4x4.TRS(pose.position, pose.rotation, Vector3.one);

            var right = m.GetColumn(0);
            var up = m.GetColumn(1);
            var forward = m.GetColumn(2);
            var position = m.GetColumn(3);

            // Negate Z on every basis vector and the translation: converts Unity's
            // left-handed, +Z-forward camera space into Nerfstudio/OpenGL's
            // right-handed, -Z-forward camera space in one step.
            return new List<List<double>>
            {
                new List<double> { right.x, up.x, -forward.x, position.x },
                new List<double> { right.y, up.y, -forward.y, position.y },
                new List<double> { -right.z, -up.z, forward.z, -position.z },
                new List<double> { 0.0, 0.0, 0.0, 1.0 }
            };
        }

        private static byte[] EncodeDepthToPng16(CapturedDepthFrame depth)
        {
            var pixelCount = depth.WidthPixels * depth.HeightPixels;
            var raw = new ushort[pixelCount];
            for (var i = 0; i < pixelCount && i < depth.DepthMeters.Length; i++)
            {
                var clampedMeters = Mathf.Clamp(depth.DepthMeters[i], 0f, DepthMaxMeters);
                raw[i] = (ushort)Mathf.RoundToInt(clampedMeters * 1000f); // millimeters
            }

            var tex = new Texture2D(depth.WidthPixels, depth.HeightPixels, TextureFormat.R16, false);
            tex.SetPixelData(raw, 0);
            tex.Apply(false);
            var bytes = tex.EncodeToPNG();
            Object.Destroy(tex);
            return bytes;
        }

        [System.Serializable]
        private class NerfstudioTransforms
        {
            public double fl_x;
            public double fl_y;
            public double cx;
            public double cy;
            public int w;
            public int h;
            public string camera_model = "OPENCV";
            public List<NerfstudioFrameEntry> frames;
        }

        [System.Serializable]
        private class NerfstudioFrameEntry
        {
            public string file_path;
            public List<List<double>> transform_matrix;
        }
    }
}
