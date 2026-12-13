"""Compatibility checks for editing ordinary synthetic guide screenshots."""

import io
import unittest

from PIL import Image, PngImagePlugin

from cqa_artifacts.core import Rejected
from cqa_artifacts.hosted.media_editor import Box, transform


class ScreenshotTransformTests(unittest.TestCase):
    def setUp(self):
        image = Image.new("RGB", (20, 16), (240, 40, 30))
        image.putpixel((7, 6), (0, 100, 160))
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Fixture description", "Synthetic image for regression checks")
        stream = io.BytesIO()
        image.save(stream, format="PNG", pnginfo=metadata)
        self.source = stream.getvalue()
        self.region = Box(x=4, y=4, width=8, height=8)

    def test_redact_flattens_pixels_preserves_outside_region_and_drops_metadata(self):
        result = transform(self.source, "redact", self.region)
        with Image.open(io.BytesIO(result)) as image:
            self.assertEqual(image.format, "PNG")
            self.assertEqual(image.mode, "RGB")
            self.assertEqual(image.size, (20, 16))
            self.assertEqual(image.getpixel((7, 6)), (0, 0, 0))
            self.assertEqual(image.getpixel((3, 4)), (240, 40, 30))
            self.assertNotIn("Fixture description", image.info)

    def test_crop_preserves_geometry_and_pixels(self):
        result = transform(self.source, "crop", self.region)
        with Image.open(io.BytesIO(result)) as image:
            self.assertEqual(image.size, (8, 8))
            self.assertEqual(image.getpixel((3, 2)), (0, 100, 160))

    def test_outline_keeps_pixels_outside_the_mark(self):
        result = transform(self.source, "outline", self.region)
        with Image.open(io.BytesIO(result)) as image:
            self.assertEqual(image.getpixel((4, 4)), (112, 64, 255))
            self.assertEqual(image.getpixel((8, 8)), (240, 40, 30))
            self.assertEqual(image.getpixel((3, 4)), (240, 40, 30))

    def test_rejects_an_edit_outside_the_screenshot(self):
        with self.assertRaisesRegex(Rejected, "extends beyond the image"):
            transform(self.source, "crop", Box(x=18, y=14, width=4, height=4))


if __name__ == "__main__":
    unittest.main()
