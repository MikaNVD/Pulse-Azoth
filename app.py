import os, ctypes, threading, time, copy, json, re, base64, io
from pathlib import Path
from engine import *

os.chdir(Path(__file__).resolve().parent)
from PIL import Image
import mss
import webview, pythoncom, win32com.client, win32gui, win32api
from time import monotonic as now

root = Path(os.environ["LOCALAPPDATA"]) / "PulseAzoth"
root.mkdir(exist_ok=True)
path = root / "profiles.json"
lock = threading.RLock()
stop = threading.Event()
cfg = copy.deepcopy(heroes)
samples = {}
regions = {}
prefs = dict(
    hero="Winston",
    brightness=100,
    speed=100,
    idle=True,
    crop=[5.35, 88.6, 14.4],
    vivid=100,
    backend="auto",
    iso=False,
    static=False,
    react=True,
    primary=True,
    alternate=True,
    melee=True,
)
PROFILE_FIELDS = (
    "brightness",
    "speed",
    "vivid",
    "static",
    "idle",
    "react",
    "primary",
    "alternate",
    "melee",
)
FACTORY = {k: prefs[k] for k in PROFILE_FIELDS}
if path.exists():
    saved = json.loads(path.read_text())
    prefs.update(saved["prefs"])
    for h, v in saved["profiles"].items():
        if h in cfg:
            for field in ("colors", "keys", "base", "mouse", "swap", "bindings"):
                if field in v:
                    cfg[h][field] = v[field]
            old = "#" + "".join(
                "%02x" % round(c * 0.21)
                for c in bytes.fromhex(heroes[h]["colors"][0][1:])
            )
            if cfg[h]["base"] == old:
                cfg[h]["base"] = kit.harmony(cfg[h]["colors"])
            if "base" not in v:
                cfg[h]["keys"] = [
                    k
                    for k in cfg[h]["keys"]
                    if k != "F"
                    and (k != "R" or h not in kit.no_reload)
                    and (k != "E" or h not in ("Bastion", "Venture"))
                ]
    samples = {k: np.array(v) for k, v in saved["samples"].items() if k in heroes}
    regions = saved.get("regions", {h: [7, 85, 6] for h in samples})
    if "regions" not in saved:
        prefs["crop"] = [5.35, 88.6, 14.4]

# Copy 1.6's global choices once. No two heroes share a mutable settings object.
for name, entry in cfg.items():
    legacy = {key: prefs[key] for key in PROFILE_FIELDS}
    stored = (
        saved["profiles"].get(name, {}).get("settings", {}) if path.exists() else {}
    )
    entry["settings"] = {key: stored.get(key, legacy[key]) for key in PROFILE_FIELDS}
for key in PROFILE_FIELDS:
    prefs.pop(key)


def enabled(h, action):
    key = action.lower() if action in ("Melee", "Primary", "Alternate") else "react"
    return cfg[h]["settings"][key]


inputs = {
    "Left click": 1,
    "Right click": 2,
    "Middle click": 4,
    "Mouse 4": 5,
    "Mouse 5": 6,
}
for k, scan, *_ in layout:
    if k in ("Fn", "Win"):
        continue
    vk = win32api.MapVirtualKey(scan, 3)
    if vk:
        inputs[k] = vk
inputs.update(
    {
        "Shift": 160,
        "RShift": 161,
        "Ctrl": 162,
        "RCtrl": 163,
        "Alt": 164,
        "AltGr": 165,
        "Del": 46,
        "Home": 36,
        "PgUp": 33,
        "PgDn": 34,
        chr(8592): 37,
        chr(8593): 38,
        chr(8594): 39,
        chr(8595): 40,
    }
)
actions = ("Shift", "E", "Q", "Melee", "Primary", "Alternate")


def defaults(o):
    keys = {
        "Shift": ["Shift"],
        "E": ["E"],
        "Q": ["Q"],
        "Melee": ["V", "Middle click"],
        "Primary": ["Left click"],
        "Alternate": ["Right click"],
    }
    for i, slot in enumerate(o["mouse"]):
        if slot in keys:
            keys[slot].append("Mouse " + str(4 + i))
    if o["swap"]:
        keys["Shift"], keys["E"] = keys["E"], keys["Shift"]
    return keys


for o in cfg.values():
    # Alt represents perk selection, independent of a hero's custom ability triggers.
    if "Alt" not in o["keys"]:
        o["keys"].append("Alt")
    o.setdefault("bindings", defaults(o))
    o["swap"] = False


def assign(h, bindings):
    if not isinstance(bindings, dict) or set(bindings) != set(actions):
        raise ValueError("Missing action")
    flat = [k for a in actions for k in bindings[a]]
    if any(k not in inputs for k in flat) or len(flat) != len(set(flat)):
        raise ValueError("Invalid or duplicate input")
    o = cfg[h]

    def physical(d):
        return {
            k
            for a in ("Shift", "E", "Q", "Melee")
            for k in d[a]
            if inputs[k] > 6 and k != "F"
        }

    old, new = physical(o["bindings"]), physical(bindings)
    o["keys"] = [k for k in o["keys"] if k == "Alt" or k not in old - new] + sorted(
        new - old - set(o["keys"])
    )
    o["bindings"] = copy.deepcopy(bindings)


def save():
    with lock:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(
                dict(
                    prefs=prefs,
                    regions=regions,
                    profiles=cfg,
                    samples={h: v.tolist() for h, v in samples.items()},
                )
            )
        )
        tmp.replace(path)


state = dict(
    device="Preview only",
    scan="Screen reading off",
    connected=False,
    auto=False,
    preview=False,
    source="Manual",
    thumb="",
    fps=0,
)
want = "--connect" in __import__("sys").argv
learn = None
last = 0
pulse = ("", 0)


def select(h, source):
    global pulse
    with lock:
        if h != prefs["hero"] or source == "Manual":
            prefs["hero"] = h
            pulse = ("", 0)
            state["preview"] = False
            save()
        state["source"] = source


def game():
    hwnd = win32gui.GetForegroundWindow()
    if not hwnd or win32gui.GetWindowText(hwnd).strip().lower() not in (
        "overwatch",
        "overwatch 2",
    ):
        return
    _, _, w, h = win32gui.GetClientRect(hwnd)
    if w < 640 or h < 360:
        return
    x, y = win32gui.ClientToScreen(hwnd, (0, 0))
    return hwnd, x, y, w, h


def down(key):
    return bool(win32api.GetAsyncKeyState(key) & 0x8000)


def trigger(k):
    global pulse
    if k in durations:
        pulse = (k, now())


def collect(active, prev, h):
    return [
        a
        for a in ("Q", "Shift", "E", "Melee", "Primary", "Alternate")
        if (active - prev).intersection(cfg[h]["bindings"][a])
    ]


def controls():
    prev = set()
    while not stop.wait(0.008):
        try:
            if not game():
                prev = set()
                continue
            h = prefs["hero"]
            bindings = cfg[h]["bindings"]
            active = {
                k for group in bindings.values() for k in group if down(inputs[k])
            }
            hits = collect(active, prev, h)
            current, stamp = pulse
            busy = now() - stamp < durations.get(current, 0)
            for k in ("Alternate", "Primary"):
                if active.intersection(bindings[k]) and k not in hits and not busy:
                    hits.append(k)
            for k in hits:
                if not enabled(h, k):
                    continue
                if (
                    busy
                    and k in ("Melee", "Primary", "Alternate")
                    and current in kit.order
                ):
                    continue
                if busy and current == "Melee" and k in ("Primary", "Alternate"):
                    continue
                if k != current or now() - stamp > 0.075:
                    with lock:
                        if prefs["hero"] == h and enabled(h, k):
                            trigger(k)
                break
            prev = active
        except Exception as e:
            state["scan"] = "Key input error: " + str(e)[:75]
            stop.wait(1)


def crop(g, board, screen, region=None):
    hwnd, x, y, w, h = g
    if board:
        a, b, c, d = 0.695, 0.085, 0.99, 0.54
    else:
        cx, cy, size = region or prefs["crop"]
        dx = size * h / w / 200
        a, b, c, d = (
            cx / 100 - dx,
            cy / 100 - size / 200,
            cx / 100 + dx,
            cy / 100 + size / 200,
        )
    box = (
        x + int(max(0, a) * w),
        y + int(max(0, b) * h),
        x + int(min(1, c) * w),
        y + int(min(1, d) * h),
    )
    if hwnd != win32gui.GetForegroundWindow():
        return
    shot = screen.grab(box)
    img = Image.frombytes("RGB", shot.size, shot.rgb)
    if hwnd == win32gui.GetForegroundWindow():
        return img


def identify(img):
    import cv2

    with lock:
        bank = [(key, w, tuple(regions[key])) for key, w in samples.items()]
    gray = np.array(
        img.convert("L").resize((88, 88), Image.Resampling.BILINEAR), dtype=np.float32
    )
    if gray.std() < 12:
        return None, 0
    scores = []
    for key, w, region in bank:
        if region == (7, 85, 6):
            area = gray[8:73, 24:87]
            sizes = (29, 31, 33, 35, 37, 39, 41)
        else:
            area = cv2.copyMakeBorder(gray, 7, 7, 7, 7, cv2.BORDER_REPLICATE)
            size = round(88 * region[2] / prefs["crop"][2])
            sizes = [d for d in (size - 6, size - 3, size, size + 3) if 14 <= d <= 102]
        t = w.reshape(32, 32).astype(np.float32)
        score = max(
            (
                cv2.minMaxLoc(
                    cv2.matchTemplate(area, cv2.resize(t, (d, d)), cv2.TM_CCOEFF_NORMED)
                )[1]
                for d in sizes
            ),
            default=0,
        )
        scores.append((score, key))
    scores.sort(reverse=True)
    s, h = scores[0] if scores else (0, None)
    if s < 0.80 or (len(scores) > 1 and s - scores[1][0] < 0.06):
        h = None
    return h, s


detector = None


def detect():
    global learn, detector
    screen = mss.MSS() if hasattr(mss, "MSS") else mss.mss()
    from icons import Detector

    detector = Detector()
    ocr = None
    candidate = None
    count = 0
    while not stop.wait(0.25):
        try:
            if not state["auto"] and not learn:
                continue
            g = game()
            if not g:
                state["scan"] = "Waiting for Overwatch in the foreground"
                candidate = None
                count = 0
                continue
            board = down(9)
            if board and learn:
                state["scan"] = "Release Tab to learn the portrait"
                continue
            if board and ocr is None:
                state["scan"] = "Loading local OCR · keep Tab held"
                from rapidocr_onnxruntime import RapidOCR

                ocr = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
                continue
            if screen is None:
                screen = mss.MSS() if hasattr(mss, "MSS") else mss.mss()
            img = crop(g, board, screen)
            if img is None:
                continue
            if board:
                lines, _ = ocr(
                    np.asarray(img.convert("RGB"))[:, :, ::-1].copy(), use_cls=False
                )
                h = read_name(lines)
                msg = h or "No clear name · try Learn portrait"
            else:
                v = feature(img)
                buf = io.BytesIO()
                img.resize((180, 180)).save(buf, "PNG")
                state["thumb"] = base64.b64encode(buf.getvalue()).decode()
                if learn:
                    with lock:
                        if learn and now() > learn[1]:
                            target = learn[0]
                            learn = None
                            if v is None:
                                state["scan"] = (
                                    "Blank crop · check HUD and display mode"
                                )
                            else:
                                samples[target] = v
                                regions[target] = list(prefs["crop"])
                                save()
                                state["scan"] = "Saved portrait for " + target
                                select(target, "Learned")
                        elif learn:
                            state["scan"] = (
                                "Learning "
                                + learn[0]
                                + " in "
                                + str(int(learn[1] - now()) + 1)
                                + "s"
                            )
                    continue
                _, x, y, w, height = g
                box = (
                    x + w - int(0.49 * height),
                    y + int(0.80 * height),
                    x + w,
                    y + height,
                )
                if win32gui.GetForegroundWindow() != g[0]:
                    continue
                tile = screen.grab(box)
                if win32gui.GetForegroundWindow() != g[0]:
                    continue
                h, s, ranks = detector.tiles(
                    Image.frombytes("RGB", tile.size, tile.rgb)
                )
                source = "Ability icons"
                if h is None:
                    h, s = identify(img)
                    source = "Portrait"
                if h is None:
                    h, s = detector.portrait(img)
                    source = "Skin match"
                msg = (
                    (h + " / " + source + " / " + str(round(s * 100)) + "% similarity")
                    if h
                    else "Waiting for clear icons or portrait"
                )
            if not state["auto"] or not game():
                continue
            if board:
                source = "Scoreboard"
            tag = (h, source)
            count = count + 1 if tag == candidate else 1
            candidate = tag
            state["scan"] = msg
            if h and count >= 2:
                select(h, source)
                if (
                    source == "Ability icons"
                    and count == 4
                    and ranks[0][2] > 0.78
                    and ranks[0][3] > 0.65
                    and v is not None
                ):
                    with lock:
                        detector.remember(h, img)
        except Exception as e:
            state["scan"] = "Recognition error · " + str(e)[:140]
            stop.wait(1)


class Aura:
    def __init__(self):
        self.sdk = win32com.client.Dispatch("aura.sdk.1")
        self.sdk.SwitchMode()
        self.devices = self.sdk.Enumerate(0)
        devices = list(self.devices)
        self.dev = next((d for d in devices if "AZOTH" in str(d.Name).upper()), None)
        if self.dev is None:
            raise RuntimeError(
                "No Azoth in Aura Sync. Found "
                + (", ".join(str(d.Name) for d in devices) or "no devices")
            )
        self.led = {}
        for i, (k, s, *_) in enumerate(layout):
            if s:
                try:
                    light = self.dev.Key(s)
                    if light is not None:
                        self.led[i] = light
                except Exception:
                    pass
        if len(self.led) < 60 or not set("WASDQE").issubset(
            {layout[i][0] for i in self.led}
        ):
            raise RuntimeError(
                "Aura did not expose per-key lighting. Try USB and check Aura Sync."
            )
        self.old = {}
        for light in self.dev.Lights:
            light.Color = 0

    def write(self, colors):
        changed = False
        for i, l in self.led.items():
            r, g, b = colors[i]
            value = r + (g << 8) + (b << 16)
            if self.old.get(i) != value:
                l.Color = value
                self.old[i] = value
                changed = True
        if changed:
            self.dev.Apply()

    def close(self):
        try:
            self.sdk.ReleaseControl()
        except Exception:
            pass


def run():
    global want
    pythoncom.CoInitialize()
    device = None
    t = 0
    start = before = now()
    n = 0
    try:
        while not stop.is_set():
            tick = now()
            try:
                if want and device is None:
                    import hid
                    from wireless import Wireless, discover

                    state["device"] = "Connecting..."
                    selection = (
                        discover(prefs["backend"])
                        if prefs["backend"] != "aura"
                        else None
                    )
                    if selection:
                        device = Wireless(selection, prefs["iso"])
                        state.update(connected=True, device=device.label)
                    else:
                        if prefs["backend"] not in ("auto", "aura"):
                            raise RuntimeError(
                                "Selected device unavailable. Check cable or receiver."
                            )
                        try:
                            device = Aura()
                        except pythoncom.com_error:
                            raise RuntimeError(
                                "No supported Azoth found. Wake the keyboard or check Aura Sync."
                            )
                        state.update(
                            connected=True,
                            device=str(device.dev.Name)
                            + " / "
                            + str(len(device.led))
                            + " keys",
                        )
                elif not want and device:
                    device.close()
                    device = None
                    state.update(connected=False, device="Preview only")
                # Take a consistent snapshot before rendering or doing any HID I/O.
                with lock:
                    h = prefs["hero"]
                    profile = cfg[h]
                    options = profile["settings"]
                    preview = state["preview"]
                    k, stamp = pulse
                t += (tick - before) * options["speed"] / 100
                before = tick
                level = 1 if preview or not options["idle"] else 0
                rgb = frame(
                    h,
                    profile,
                    t,
                    level,
                    k,
                    max(0, tick - stamp),
                    options["vivid"],
                    options["static"] and not preview,
                )
                output = [
                    [round(v * options["brightness"] / 100) for v in c] for c in rgb
                ]
                if device:
                    device.write(output)
                    if isinstance(device, Wireless):
                        state["device"] = (
                            f"{device.label} / {82 if device.iso else 81} keys / {state['fps']} fps / {device.retries} retries"
                        )
                state["rgb"] = output
                n += 1
                if tick - start > 1:
                    state["fps"] = round(n / (tick - start))
                    n = 0
                    start = tick
            except Exception as e:
                if device:
                    device.close()
                device = None
                want = False
                state.update(
                    connected=False, device="Connection failed · " + str(e)[:180]
                )
            stop.wait(max(0.002, 1 / 30 - (now() - tick)))
    finally:
        if device:
            device.close()
        device = None
        pythoncom.CoUninitialize()


class Api:
    def init(self):
        return dict(roster=cfg, layout=layout, prefs=prefs, inputs=list(inputs))

    def profile(self, h, changes):
        global pulse
        with lock:
            if h not in cfg:
                raise ValueError("Unknown hero")
            settings = cfg[h]["settings"].copy()
            if changes is None:
                settings = FACTORY.copy()
            else:
                for key, value in changes.items():
                    if key not in PROFILE_FIELDS:
                        raise ValueError("Unknown profile field")
                    if type(FACTORY[key]) is bool:
                        if type(value) is not bool:
                            raise ValueError("Expected boolean")
                    else:
                        low, high = {
                            "brightness": (5, 100),
                            "speed": (35, 200),
                            "vivid": (0, 100),
                        }[key]
                        value = max(low, min(high, int(value)))
                    settings[key] = value
            cfg[h]["settings"] = settings
            if h == prefs["hero"]:
                pulse = ("", 0)
                state["preview"] = False
            save()
            return settings

    def bind(self, h, bindings):
        with lock:
            assign(h, defaults(heroes[h]) if bindings is None else bindings)
            save()
            return copy.deepcopy(cfg[h])

    def poll(self):
        return dict(
            state,
            hero=prefs["hero"],
            saved=list(samples),
            cached=list(detector.extra) if detector else [],
            learning=bool(learn),
        )

    def act(self, key, v=None):
        global want, learn
        with lock:
            h = prefs["hero"]
            if key == "hero" and v in heroes:
                learn = None
                select(v, "Manual")
            elif key == "backend" and v in (
                "auto",
                "usb",
                "receiver",
                "xusb",
                "xrf",
                "aura",
            ):
                prefs[key] = v
            elif key == "iso":
                prefs[key] = bool(v)
            elif key == "connect":
                want = bool(v)
            elif key == "trigger":
                trigger(v)
            elif key == "preview":
                state["preview"] = bool(v)
            elif key == "auto":
                state.update(
                    auto=bool(v),
                    scan="Looking for game…" if v else "Screen reading off",
                    thumb="",
                )
                learn = None
            elif key == "learn":
                learn = (h, now() + 6) if v else None
                state["scan"] = (
                    "Switch to the game within 6 seconds" if v else "Capture cancelled"
                )
            elif key == "forget":
                if detector and h in detector.extra:
                    detector.extra.pop(h)
                    detector.cache.write_text(json.dumps(detector.extra))
                samples.pop(h, None)
                regions.pop(h, None)
                state["thumb"] = ""
            elif key == "crop" and len(v) == 3:
                prefs[key] = [max(1, min(m, float(a))) for m, a in zip((25, 99, 15), v)]
            elif key == "swap":
                cfg[h]["swap"] = bool(v)
            elif (
                key == "mouse"
                and len(v) == 2
                and all(k in ("Shift", "E", "Q", "Melee", "Off") for k in v)
            ):
                cfg[h]["mouse"] = v
            elif key == "harmonize":
                cfg[h]["base"] = kit.harmony(cfg[h]["colors"])
            elif key == "base" and re.fullmatch("#[0-9a-fA-F]{6}", v):
                cfg[h]["base"] = v
            elif key == "reset":
                options = cfg[h]["settings"]
                prior = cfg[h]["bindings"]
                cfg[h] = copy.deepcopy(heroes[h])
                cfg[h]["settings"] = options
                cfg[h]["bindings"] = defaults(heroes[h])
                assign(h, prior)
            elif key == "keys" and v in rows_joined and v not in ("F", "Alt"):
                keys = cfg[h]["keys"]
                if v in keys:
                    keys.remove(v)
                else:
                    keys.append(v)
            elif (
                key == "colors"
                and len(v) == 2
                and all(re.fullmatch("#[0-9a-fA-F]{6}", c) for c in v)
            ):
                cfg[h]["colors"] = v
            save()
            return cfg[h]


rows_joined = {x[0] for x in layout}
if __name__ == "__main__":
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
    except Exception:
        pass
    window = webview.create_window(
        "Pulse  /  ROG Azoth 1.7",
        html=Path("ui.html").read_text(encoding="utf8"),
        js_api=Api(),
        width=1150,
        height=800,
        min_size=(920, 620),
        background_color="#101217",
    )
    threads = [threading.Thread(target=f, daemon=True) for f in (run, controls, detect)]
    for thread in threads:
        thread.start()
    try:
        webview.start(gui="edgechromium")
    finally:
        stop.set()
        threads[0].join(3)
