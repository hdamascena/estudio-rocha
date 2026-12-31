import importlib.util
import unittest

import revisao


def fixture():
    return dict(duration=9, brand="Equipe", scenes=[
        dict(start=i, end=i+3, transition="Zoom", subject="final", style="animação",
             hook="Como?", motion=[i+1]) for i in (0, 3, 6)])


class Review(unittest.TestCase):
    def test_repeat(self):
        report = revisao.audit(fixture(), [(str(i), fixture()) for i in range(3)])
        self.assertEqual(report["faltam_anteriores"], 0)
        self.assertEqual(report["alertas"][0]["tipo"], "transicao_repetida")
        self.assertEqual(report["alertas"][0]["t"], 6)
        self.assertEqual(len(report["alertas"]), 4)

    def test_hold(self):
        plan = fixture()
        plan["scenes"][0].update(motion=[], hold=True)
        plan["scenes"][1].update(motion=[])
        report = revisao.audit(plan)
        self.assertEqual(report["alertas"][0], dict(tipo="sem_acao_marcada", t=3, fim=6))
        self.assertEqual(len(report["alertas"]), 2)

    def test_reject_invalid(self):
        for update in [dict(start=2), dict(end=10), dict(motion=[1]), dict(motion=[float("nan")])]:
            plan = fixture()
            plan["scenes"][1].update(update)
            with self.assertRaises(ValueError):
                revisao.audit(plan)
        other = fixture()
        other["brand"] = "outra"
        with self.assertRaises(ValueError):
            revisao.audit(fixture(), [("outro", other)])

    @unittest.skipUnless(importlib.util.find_spec("cv2"), "OpenCV opcional")
    def test_scale_and_color(self):
        import cv2
        import numpy as np
        img = np.zeros((400, 400, 3), np.uint8)
        self.assertFalse(revisao.compare(img, img, 0)["alertas"])
        self.assertIn("mudanca_nas_bordas", revisao.compare(img, 255-img, 1)["alertas"])
        for x, y, r in np.random.default_rng(42).integers(0, 300, (100, 3)):
            cv2.circle(img, (int(x)+50, int(y)+50), int(r%12)+2, (200, 200, 200), -1)
        mat = cv2.getRotationMatrix2D((200, 200), 0, 1.25)
        zoom = cv2.warpAffine(img, mat, (400, 400))
        self.assertIn("salto_de_escala", revisao.compare(img, zoom, 1)["alertas"])


if __name__ == "__main__":
    unittest.main()
