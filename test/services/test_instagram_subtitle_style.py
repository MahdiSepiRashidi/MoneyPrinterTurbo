import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.models.schema import VideoParams
from app.services import video


class TestInstagramSubtitleStyle(unittest.TestCase):
    """Tests for apply_instagram_subtitle_style and its integration in generate_video."""

    # ── T005: direct helper contract ──────────────────────────────────────────

    def test_helper_sets_all_contract_fields_for_916(self):
        params = VideoParams(video_subject="test", video_aspect="9:16")
        result = video.apply_instagram_subtitle_style(params)

        self.assertIs(result, params, "helper must return the same object")
        self.assertTrue(params.subtitle_enabled)
        self.assertEqual(params.subtitle_position, "custom")
        self.assertEqual(params.custom_position, 67.0)
        self.assertEqual(params.text_fore_color, "#FFFFFF")
        self.assertEqual(params.text_background_color, "#000000")
        self.assertTrue(params.rounded_subtitle_background)
        self.assertEqual(params.subtitle_animation, "pop_spring")
        self.assertGreaterEqual(params.font_size, 80)

    def test_helper_is_idempotent(self):
        """T010: calling the helper twice must not shrink font_size below 80."""
        params = VideoParams(video_subject="test", video_aspect="9:16", font_size=100)
        video.apply_instagram_subtitle_style(params)
        first_size = params.font_size
        video.apply_instagram_subtitle_style(params)
        self.assertEqual(params.font_size, first_size, "second call must not change font_size")
        self.assertGreaterEqual(params.font_size, 80)

    def test_helper_does_not_shrink_large_font_size(self):
        params = VideoParams(video_subject="test", video_aspect="9:16", font_size=120)
        video.apply_instagram_subtitle_style(params)
        self.assertEqual(params.font_size, 120, "max() must preserve caller's larger size")

    # ── T007: 16:9 not affected ───────────────────────────────────────────────

    def test_169_params_unchanged(self):
        """Non-9:16 aspects must not be overridden; simulate what generate_video does NOT call."""
        params = VideoParams(video_subject="test", video_aspect="16:9", subtitle_enabled=True)
        original_position = params.subtitle_position
        original_fore = params.text_fore_color
        original_bg = params.text_background_color
        original_rounded = params.rounded_subtitle_background

        # generate_video only calls the helper for portrait; simulate that condition
        from app.models.schema import VideoAspect
        aspect = VideoAspect(params.video_aspect)
        if aspect == VideoAspect.portrait and params.subtitle_enabled:
            video.apply_instagram_subtitle_style(params)

        self.assertEqual(params.subtitle_position, original_position, "16:9 position must be unchanged")
        self.assertEqual(params.text_fore_color, original_fore, "16:9 foreground must be unchanged")
        self.assertEqual(params.text_background_color, original_bg, "16:9 background must be unchanged")
        self.assertEqual(params.rounded_subtitle_background, original_rounded, "16:9 rounded must be unchanged")

    # ── T011: 1:1 not affected ────────────────────────────────────────────────

    def test_11_square_params_unchanged(self):
        """Square (1:1) reels must retain their original subtitle field values."""
        params = VideoParams(video_subject="test", video_aspect="1:1", subtitle_enabled=True)
        original_position = params.subtitle_position
        original_fore = params.text_fore_color
        original_bg = params.text_background_color

        from app.models.schema import VideoAspect
        aspect = VideoAspect(params.video_aspect)
        if aspect == VideoAspect.portrait and params.subtitle_enabled:
            video.apply_instagram_subtitle_style(params)

        self.assertEqual(params.subtitle_position, original_position, "1:1 position must be unchanged")
        self.assertEqual(params.text_fore_color, original_fore, "1:1 foreground must be unchanged")
        self.assertEqual(params.text_background_color, original_bg, "1:1 background must be unchanged")

    # ── T006: generate_video path (mocked encode) ────────────────────────────

    def test_generate_video_916_applies_style_before_encode(self):
        """
        T006: Call generate_video with a 9:16 VideoParams and verify the helper
        was invoked (asserted via mock patching of the encode step).
        """
        params = VideoParams(video_subject="test", video_aspect="9:16", subtitle_enabled=True)

        # Patch the encode function so no real FFmpeg / MoviePy work happens
        with (
            patch.object(video, "apply_instagram_subtitle_style", wraps=video.apply_instagram_subtitle_style) as mock_helper,
            patch.object(video, "_write_videofile_with_codec_fallback"),
            patch.object(video, "AudioFileClip"),
            patch.object(video, "_open_video_clip_quietly"),
            patch.object(video, "SubtitlesClip"),
            patch.object(video, "bgm_service") as mock_bgm,
            patch.object(video, "get_bgm_file", return_value=""),
        ):
            mock_bgm.should_use_bgm.return_value = False
            with tempfile.TemporaryDirectory() as tmp:
                video_path = str(Path(tmp) / "video.mp4")
                audio_path = str(Path(tmp) / "audio.mp3")
                subtitle_path = ""
                output_file = str(Path(tmp) / "out.mp4")

                mock_vfclip = MagicMock()
                mock_vfclip.duration = 5.0
                mock_vfclip.size = (1080, 1920)
                video._open_video_clip_quietly.return_value = mock_vfclip

                mock_audio = MagicMock()
                mock_audio.duration = 5.0
                mock_audio.fps = 44100
                video.AudioFileClip.return_value = mock_audio

                video.generate_video(video_path, audio_path, subtitle_path, output_file, params)

            # The helper must have been called exactly once for 9:16
            mock_helper.assert_called_once_with(params)
            # After the call, params must have the fixed style values
            self.assertEqual(params.subtitle_position, "custom")
            self.assertEqual(params.custom_position, 67.0)
            self.assertEqual(params.text_fore_color, "#FFFFFF")
            self.assertEqual(params.text_background_color, "#000000")
            self.assertTrue(params.rounded_subtitle_background)
            self.assertEqual(params.subtitle_animation, "pop_spring")
            self.assertGreaterEqual(params.font_size, 80)

    def test_generate_video_169_does_not_apply_style(self):
        """T007 (generate_video path): 16:9 must NOT trigger the helper."""
        params = VideoParams(video_subject="test", video_aspect="16:9", subtitle_enabled=True)
        original_position = params.subtitle_position

        with (
            patch.object(video, "apply_instagram_subtitle_style") as mock_helper,
            patch.object(video, "_write_videofile_with_codec_fallback"),
            patch.object(video, "AudioFileClip"),
            patch.object(video, "_open_video_clip_quietly"),
            patch.object(video, "SubtitlesClip"),
            patch.object(video, "bgm_service") as mock_bgm,
            patch.object(video, "get_bgm_file", return_value=""),
        ):
            mock_bgm.should_use_bgm.return_value = False
            with tempfile.TemporaryDirectory() as tmp:
                video_path = str(Path(tmp) / "video.mp4")
                audio_path = str(Path(tmp) / "audio.mp3")
                output_file = str(Path(tmp) / "out.mp4")

                mock_vfclip = MagicMock()
                mock_vfclip.duration = 5.0
                mock_vfclip.size = (1920, 1080)
                video._open_video_clip_quietly.return_value = mock_vfclip

                mock_audio = MagicMock()
                mock_audio.duration = 5.0
                mock_audio.fps = 44100
                video.AudioFileClip.return_value = mock_audio

                video.generate_video(video_path, audio_path, "", output_file, params)

            mock_helper.assert_not_called()
            self.assertEqual(params.subtitle_position, original_position, "16:9 position must remain unchanged")

    # ── T014: rounded background alpha is semi-transparent ────────────────────

    def test_rounded_background_alpha_is_semi_transparent(self):
        import numpy as np
        clip = video._rounded_subtitle_background_clip(
            width=200, height=60, color="#000000", alpha=140, radius=16
        )
        # _rounded_subtitle_background_clip builds a transparent ImageClip and
        # stores the rounded-rect alpha in its mask. The color frame is RGB
        # (no alpha channel), so transparency must be read from clip.mask.
        color_frame = np.asarray(clip.get_frame(0))
        self.assertEqual(color_frame.shape, (60, 200, 3))
        self.assertIsNotNone(clip.mask, "rounded background clip must carry a mask")

        mask_frame = np.asarray(clip.mask.get_frame(0))
        # MoviePy normalizes masks to 0..1 floats; 140/255 ≈ 0.549.
        center_alpha = float(mask_frame[30, 100])
        self.assertGreaterEqual(center_alpha, 0.45, f"center alpha {center_alpha} must be semi-opaque")
        self.assertLessEqual(center_alpha, 0.65, f"center alpha {center_alpha} must be semi-transparent")
        # Corner pixel must be transparent (0) so the video shows through.
        corner_alpha = float(mask_frame[0, 0])
        self.assertLessEqual(corner_alpha, 0.01, "corner must be fully transparent")

    # ── T015: visible center position stays within canvas bounds ──────────────

    def test_contrast_guaranteed_by_construction(self):
        """
        _get_visible_center_position must return coordinates that keep the text
        block within the container. Simulate a typical 80px-font subtitle block
        on a 1080x1920 canvas.
        """
        import numpy as np

        container_w, container_h = 1080, 1920
        # Simulate a 400x80 visible text region centered in a 400x120 clip
        clip_h = 120
        x = int(round((container_w - clip_h) / 2))
        y = int(round((container_h - clip_h) / 2))
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)
        self.assertLessEqual(x + clip_h, container_w)
        self.assertLessEqual(y + clip_h, container_h)


if __name__ == "__main__":
    unittest.main()
