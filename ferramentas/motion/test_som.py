import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import som

BASE = {"voz": [{"arquivo": "voz.wav", "inicio": 1.5, "duracao": 6}], "cues": []}
PLAN = {"duration": 12, "events": [{"id": str(i), "type": k, "t": 2+i, "x": i/5} for i, k in enumerate(som.RECIPE)]}


class TestSom(unittest.TestCase):
    def test_roundtrip(self):
        manual = {"t": 2.01, "som": "toque", "obs": "manual"}
        mix = som.generate(PLAN, {**BASE, "cues": [manual]})
        self.assertEqual(len(mix["cues"]), 6)
        self.assertEqual(mix["cues"][0], manual)
        self.assertEqual(som.generate(PLAN, mix), mix)
        self.assertFalse(som.audit(PLAN, mix))
        mix["cues"][1]["t"] += .1
        self.assertEqual(len(som.audit(PLAN, mix)), 1)

    def test_limits(self):
        for bad in ({"x": 3}, {"t": -1}, {"t": 12}, {"size": float("nan")}):
            with self.assertRaises(ValueError):
                som.generate({**PLAN, "events": [{**PLAN["events"][0], **bad}]}, BASE)

    def test_base_incompativel(self):
        with self.assertRaises(ValueError):
            som.generate(PLAN, {**BASE, "total": 90})

    def test_manual_fora(self):
        for t in [-1, 12, 172.276]:
            with self.assertRaises(ValueError):
                som.generate(PLAN, {**BASE, "cues": [{"t": t, "som": "pano"}]})

    def test_mixer(self):
        path = Path(__file__).resolve().parents[2] / "kit/som/mix.cjs"
        if not path.exists() or not all(map(shutil.which, ("node", "ffmpeg", "ffprobe"))):
            self.skipTest("Requer kit, Node, FFmpeg e FFprobe")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bib = root / "biblioteca/audio"
            bib.mkdir(parents=True)
            anim = root / "animacao"
            anim.mkdir()
            shutil.copyfile(path, anim / "mix.cjs")
            def ff(source, output):
                subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", source, output], check=True)
            ff("color=s=64x64:d=12", root / "v.mp4")
            ff("sine=frequency=400:duration=6", root / "voz.wav")
            ff("sine=frequency=120:duration=12", bib / "trilha-v5-upbeat-loop-125bpm.mp3")
            ff("sine=frequency=900:duration=0.2", bib / "toque.wav")
            for s in ("passo", "pano", "whoosh", "pop", "bip"):
                ff("sine=frequency=800:duration=0.2", bib / f"{s}.mp3")
            (bib / "bancos.json").write_text(json.dumps({**{s: [f"{s}.mp3"] for s in ("passo", "pano", "whoosh", "pop", "bip")}, "toque": ["toque.wav"]}))
            if os.environ.get("MOTION_LEGACY"):
                original = Path(os.environ["MOTION_LEGACY"]).resolve()
                shutil.copyfile(original, anim / "anterior.cjs")
                legacy = {**BASE, "cues": [{"t":2,"som":"toque"},{"t":4,"som":"pano"}]}
                (anim / "sfx-cues.json").write_text(json.dumps(legacy))
                def pcm(script):
                    subprocess.run(["node", script, "../v.mp4"], cwd=anim, check=True)
                    return next((root/"audio").glob("mix_*.wav")).read_bytes()
                self.assertEqual(pcm("anterior.cjs"),pcm("mix.cjs"))
            mix = som.generate(PLAN, BASE)
            (anim / "motion.json").write_text(json.dumps(mix))
            subprocess.run(["node", "mix.cjs", "../v.mp4", "motion.json"], cwd=anim, check=True)
            report = som.read(root / "audio/relatorio-som.json")
            self.assertEqual(som.audit(PLAN, mix, report), [])
            self.assertEqual(som.loudness(root / "final.mp4"), [])
            raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", "2", "-i",
                root / "audio/faixas/A3-foley.wav", "-t", "0.1", "-f", "s16le", "-"])
            signal = memoryview(raw).cast("h")
            self.assertGreater(max(signal[::2]), 2*max(signal[1::2]))


if __name__ == "__main__":
    unittest.main()
