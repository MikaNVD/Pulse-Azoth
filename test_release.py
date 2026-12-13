"""Release checks. Never open a keyboard, capture the screen or read personal settings."""

import os
import tempfile
from pathlib import Path
import copy
import unittest

temp = tempfile.TemporaryDirectory()
os.environ["LOCALAPPDATA"] = temp.name
import app
import wireless
import icons
from engine import heroes, frame, layout, durations


class ReleaseTests(unittest.TestCase):
    def test_profiles_survive_restart(self):
        # Launch two separate processes with a synthetic 1.6 settings file.
        import sys, subprocess, json

        with tempfile.TemporaryDirectory() as folder:
            env = dict(os.environ, LOCALAPPDATA=folder)
            file = Path(folder) / "PulseAzoth" / "profiles.json"
            file.parent.mkdir()
            file.write_text(
                json.dumps(
                    dict(
                        prefs={"brightness": 73, "static": True, "idle": False},
                        profiles={},
                        samples={},
                    )
                )
            )
            first = """
import app
api=app.Api()
assert all(o['settings']['brightness']==73 for o in app.cfg.values())
api.profile('Ana',dict(static=False,idle=True,speed=170,brightness=47,primary=False))
api.profile('Sigma',dict(static=True,react=False,melee=False,primary=False,alternate=False))
api.act('hero','Ana')
api.act('reset')
assert not app.enabled('Ana','Primary')
assert app.enabled('Ana','Q')
api.act('preview',True)
app.trigger('Q')
app.select('Sigma','Ability icons')
assert not app.state['preview'] and not app.pulse[0]
assert not any(app.enabled('Sigma',k) for k in app.durations)
"""
            second = """
import app
assert app.prefs['hero']=='Sigma'
assert app.cfg['Sigma']['settings']['static'] and not app.enabled('Sigma','Q')
ana=app.cfg['Ana']['settings']
assert ana['speed']==170 and ana['brightness']==47 and ana['idle'] and not ana['static']
assert app.cfg['Winston']['settings']['brightness']==73
assert app.enabled('Winston','Primary')
api=app.Api()
api.profile('Winston',ana)
api.profile('Ana',None)
assert app.cfg['Ana']['settings']==app.FACTORY
assert app.cfg['Winston']['settings']['speed']==170
"""
            for code in (first, second):
                subprocess.run([sys.executable, "-c", code], check=True, env=env)

    def test_device_isolation(self):
        for mode, (pid, label) in wireless.MODELS.items():

            def devices(vid, p):
                return (
                    [{"usage_page": 0xFF00, "path": "mock"}]
                    if (vid, p) == (0xB05, pid)
                    else []
                )

            self.assertEqual(wireless.discover(mode, devices), (mode, label, "mock"))
            if mode.startswith("x"):
                self.assertIsNone(wireless.discover("auto", devices))
        self.assertIsNone(wireless.discover("auto", lambda *_: [{"usage_page": 1}]))

    def test_ability_and_melee(self):
        for h, o in app.cfg.items():
            self.assertEqual(app.collect({"Middle click"}, set(), h), ["Melee"])
            self.assertEqual(app.collect({"V"}, set(), h), ["Melee"])
            for k, d in durations.items():
                for fraction in (0, 0.25, 0.5, 0.75, 1):
                    rgb = frame(h, o, 0.7, 0, k, d * fraction, static=True)
                    self.assertEqual(len(rgb), len(layout))
                    self.assertTrue(all(0 <= v <= 255 for row in rgb for v in row))

    def test_profile_isolation(self):
        orig = copy.deepcopy(app.cfg)
        try:
            mapping = copy.deepcopy(orig["Ana"]["bindings"])
            mapping["E"].append("Alt")
            app.assign("Ana", mapping)
            app.assign("Ana", orig["Ana"]["bindings"])
            self.assertIn("Alt", app.cfg["Ana"]["keys"])
            self.assertEqual(orig["Sigma"], app.cfg["Sigma"])
            self.assertFalse(Path(app.path).exists())
        finally:
            app.cfg = orig

    def test_reference_coverage(self):
        d = icons.Detector()
        self.assertEqual(set(d.keys), set(heroes))
        self.assertEqual(set(d.facekeys), set(heroes))
        self.assertFalse(d.extra)

    def test_ack_and_retry(self):
        driver = wireless.Wireless.__new__(wireless.Wireless)
        driver.ids = wireless.ids
        driver.refresh = 0
        driver.old = {}
        driver.iso = False
        driver.retries = 0
        batches = []

        def send(rows):
            batches.append(len(rows))
            if len(batches) == 1:
                raise wireless.DeviceUnavailable("simulated dropped reply")

        driver.direct = send
        driver.write([[255, 10, 5]] * 81)
        self.assertEqual(driver.retries, 1)
        self.assertEqual(len(driver.old), 81)
        self.assertLessEqual(max(batches), 14)


if __name__ == "__main__":
    unittest.main()
