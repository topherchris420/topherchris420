"""Check the published profile media contract without a renderer."""
import json
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "zigzag-toast"


def webp_chunks(path):
    content = path.read_bytes()
    assert content[:4] == b"RIFF" and content[8:12] == b"WEBP"
    assert struct.unpack_from("<I", content, 4)[0] + 8 == len(content)
    pos = 12
    while pos < len(content):
        name, size = struct.unpack_from("<4sI", content, pos)
        yield name, content[pos + 8:pos + 8 + size]
        pos += 8 + size + size % 2
    assert pos == len(content)


def embedded_images(content):
    length, kind = struct.unpack_from("<I4s", content, 12)
    assert kind == b"JSON"
    doc = json.loads(content[20:20 + length])
    binary = 28 + length
    images = {}
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = binary + view.get("byteOffset", 0)
        images[image.get("name")] = content[start:start + view["byteLength"]]
    return images


class ZigzagToastTest(unittest.TestCase):
    def test_profile_has_reduced_motion_and_keeps_archive(self):
        readme = (ROOT / "README.md").read_text()
        self.assertIn('media="(prefers-reduced-motion: reduce)" srcset="assets/zigzag-toast/still.webp"', readme)
        self.assertIn('src="assets/zigzag-toast/zigzag-toast.webp"', readme)
        self.assertIn("assets/pine-gap-boogie/README.md", readme)
        self.assertTrue((ROOT / "assets/pine-gap-boogie/side-b.mp4").is_file())

    def test_webp_loop_and_nonanimated_alternative(self):
        chunks = list(webp_chunks(ASSETS / "zigzag-toast.webp"))
        frames = [data for name, data in chunks if name == b"ANMF"]
        self.assertGreater(len(frames), 20)
        duration = sum(int.from_bytes(data[12:15], "little") for data in frames)
        self.assertAlmostEqual(duration, 4333, delta=120)
        self.assertEqual([data[4:6] for name, data in chunks if name == b"ANIM"], [b"\0\0"])
        self.assertNotIn(b"ANIM", [name for name, _ in webp_chunks(ASSETS / "still.webp")])

    def test_avatar_and_glass_share_a_single_animation(self):
        content = (ASSETS / "zigzag-toast.glb").read_bytes()
        magic, version, size, length, kind = struct.unpack_from("<4sIII4s", content)
        self.assertEqual((magic, version, size, kind), (b"glTF", 2, len(content), b"JSON"))
        doc = json.loads(content[20:20 + length])
        self.assertGreater(len(doc["skins"][0]["joints"]), 20)
        self.assertNotIn("Side A - vinyl", [node.get("name") for node in doc["nodes"]])
        clip, = doc["animations"]
        self.assertEqual(clip["name"], "A Toast to the Zigzag Idiot")
        tracks = {(doc["nodes"][channel["target"]["node"]].get("name"),
                   channel["target"]["path"]): channel["sampler"]
                  for channel in clip["channels"]}
        for node, path in [("R UpperArm", "rotation"), ("Head", "rotation"),
                           ("Toast glass", "translation"), ("Toast glass", "rotation")]:
            input_accessor = doc["accessors"][clip["samplers"][tracks[node, path]]["input"]]
            self.assertGreaterEqual(input_accessor["count"], 30)
            self.assertAlmostEqual(input_accessor["max"][0] - input_accessor["min"][0], 4.25, places=2)


    def test_period_wardrobe_does_not_replace_the_portrait(self):
        original = ROOT / "assets" / "pine-gap-boogie" / "pine-gap-boogie.glb"
        dressed = ASSETS / "zigzag-toast.glb"
        original_images = embedded_images(original.read_bytes())
        dressed_images = embedded_images(dressed.read_bytes())
        for name in ["chrisw_head", "chrisw_lens"]:
            self.assertEqual(dressed_images[name], original_images[name])
        self.assertIn("Tobacco wool and ivory poplin", dressed_images)
        self.assertNotIn("chrisw_body", dressed_images)
        content = dressed.read_bytes()
        length, = struct.unpack_from("<I", content, 12)
        doc = json.loads(content[20:20 + length])
        names = {node.get("name") for node in doc["nodes"]}
        self.assertIn("Open ivory collar and tweed lapels", names)
        self.assertNotIn("Dinner table", names)
