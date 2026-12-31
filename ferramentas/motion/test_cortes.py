import math
from pathlib import Path
import shutil
import tempfile
import unittest
import wave

from cortes import propor, silencios


def trecho(t):
    return {"words": [{"w": w, "s": t + i*.2, "e": t + i*.2 + .15}
                      for i, w in enumerate("Hoje vamos aprender algo.".split())]}


class TestCortes(unittest.TestCase):
    def test_preservar(self):
        p = propor([trecho(0), trecho(2)], 4)
        self.assertEqual([x["tipo"] for x in p["marcadores"]], ["retomada", "pausa"])
        self.assertEqual(p["cortes"], [dict(id=1, inicio=0, fim=4)])

    def test_retomada(self):
        p = propor({"segments": [trecho(0), trecho(2)]}, 4, retomadas=True)
        self.assertEqual(p["cortes"], [dict(id=1, inicio=1.9, fim=4)])

    def test_limites(self):
        for dados in [[], [trecho(2), trecho(0)], [trecho(4)], [{"words": []}]]:
            with self.assertRaises(ValueError):
                propor(dados, 4)
        with self.assertRaises(ValueError):
            propor([trecho(0)], math.nan)

    def test_fala(self):
        p = propor([trecho(0), trecho(2)], 4, audio=[(0, .7), (2, 3)])
        self.assertEqual(len(p["cortes"]), 1)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg ausente")
    def test_silencio(self):
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / "teste áudio.wav"
            with wave.open(str(arq), "wb") as f:
                f.setparams((1, 2, 8000, 0, "NONE", ""))
                f.writeframes(b"\x00\x00" * 32000)
            p = propor([trecho(0), trecho(2)], 4, audio=silencios(arq))
            self.assertEqual(len(p["cortes"]), 2)
            self.assertAlmostEqual(p["cortes"][0]["fim"], .9)
            self.assertGreaterEqual(2 - p["cortes"][1]["inicio"], .15)


if __name__ == "__main__":
    unittest.main()
