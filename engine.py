from math import sin, cos, hypot, atan2, pi, exp
import unicodedata
import numpy as np

# Every expression is a separate spatial field. x,y are coordinates in key widths.
heroes = {}
fields = {}


def add(name, role, colors, title, extra, fn):
    heroes[name] = dict(
        role=role,
        colors=["#" + v for v in colors.split()],
        title=title,
        keys="W A S D Shift Ctrl Space Q E F V".split() + list(extra.upper()),
    )
    fields[name] = fn


add(
    "D.Mon",
    "Tank",
    "d537ff 80ffda",
    "Twin reactors",
    "r",
    lambda x, y, r, a, t: cos(hypot(abs(x) - 4, y) * 2 - t * 7),
)
add(
    "D.Va",
    "Tank",
    "ff2897 49faff",
    "Boost trails",
    "",
    lambda x, y, r, a, t: cos(x * 1.1 + abs(y) * 2 - t * 9),
)
add(
    "Domina",
    "Tank",
    "ffc047 c545ff",
    "Prism wall",
    "r",
    lambda x, y, r, a, t: cos((abs(x) + abs(y) * 2) * 1.5 - t * 3),
)
add(
    "Doomfist",
    "Tank",
    "f73024 ffbc35",
    "Seismic impact",
    "",
    lambda x, y, r, a, t: cos(hypot(x + 5, y - 2) * 1.3 - t * 8),
)
add(
    "Hazard",
    "Tank",
    "b442ff 71ff30",
    "Crystal spikes",
    "r",
    lambda x, y, r, a, t: sin(y * 2 + t * 5 + abs((x % 4) - 2) * 3),
)
add(
    "Junker Queen",
    "Tank",
    "ff3654 4cafff",
    "Magnetic return",
    "r",
    lambda x, y, r, a, t: cos(abs(x) * 1.6 + t * 7 + y),
)
add(
    "Mauga",
    "Tank",
    "ff4822 ffdb57",
    "Chain fire",
    "r",
    lambda x, y, r, a, t: sin(2 * x - 10 * t + pi * (y > 0)),
)
add(
    "Orisa",
    "Tank",
    "72ff35 ffd631",
    "Javelin spin",
    "",
    lambda x, y, r, a, t: sin(3 * a + 2 * r - t * 6),
)
add(
    "Ramattra",
    "Tank",
    "9734ff ff7851",
    "Nemesis",
    "r",
    lambda x, y, r, a, t: cos(r * 2 + sin(t * 3) * 5),
)
add(
    "Reinhardt",
    "Tank",
    "ffac28 bdeaff",
    "Hammer arc",
    "",
    lambda x, y, r, a, t: cos(2 * a - 5 * t + r * 0.4),
)
add(
    "Roadhog",
    "Tank",
    "ffdf12 55ff92",
    "Chain hook",
    "r",
    lambda x, y, r, a, t: cos(x * 0.9 + 6 * sin(3 * t) + y * 0.5),
)
add(
    "Sigma",
    "Tank",
    "55deff 906aff",
    "Binary orbit",
    "",
    lambda x, y, r, a, t: cos(
        hypot(x - 5 * cos(t * 2), y - 2 * sin(t * 2)) * 1.6 - t * 3
    ),
)
add(
    "Winston",
    "Tank",
    "329aff fff345",
    "Tesla arcs",
    "r",
    lambda x, y, r, a, t: cos(y * 2.1 + 2 * sin(2 * x + 8 * t) + sin(4 * x - 11 * t)),
)
add(
    "Wrecking Ball",
    "Tank",
    "ff912a 67eaff",
    "Grapple swing",
    "r",
    lambda x, y, r, a, t: cos(1.7 * hypot(x - 6 * sin(t * 2), y - 2 * cos(t * 4))),
)
add(
    "Zarya",
    "Tank",
    "ff3caa 637cff",
    "Gravity well",
    "r",
    lambda x, y, r, a, t: sin(2 * r + 2 * a + t * 6),
)
add(
    "Anran",
    "Damage",
    "ff3319 ffd025",
    "Phoenix wings",
    "r",
    lambda x, y, r, a, t: cos(y * 1.6 + abs(x) * 0.8 + 3 * sin(t * 2)),
)
add(
    "Ashe",
    "Damage",
    "ff5729 ffe19c",
    "Fuse line",
    "r",
    lambda x, y, r, a, t: sin(x * 0.7 - t * 5 + sin(y * 4 + t)),
)
add(
    "Bastion",
    "Damage",
    "ff9835 92ff4c",
    "Rotary burst",
    "r",
    lambda x, y, r, a, t: cos(3 * x + 2 * y - 8 * t),
)
add(
    "Cassidy",
    "Damage",
    "ff2926 ffc559",
    "High noon",
    "r",
    lambda x, y, r, a, t: cos(6 * a + t * 3),
)
add(
    "Echo",
    "Damage",
    "48eaff e3efff",
    "Mirror flight",
    "",
    lambda x, y, r, a, t: sin(abs(x) * 0.9 + cos(t * 3) * 4 - y),
)
add(
    "Emre",
    "Damage",
    "ff7930 45edff",
    "Pulse rifle",
    "r",
    lambda x, y, r, a, t: cos(x * 2 - t * 8 + sin(y + t * 3)),
)
add(
    "Freja",
    "Damage",
    "38edff ff552a",
    "Bolts",
    "r",
    lambda x, y, r, a, t: cos(x * 1.8 - 9 * t - y * y),
)
add(
    "Genji",
    "Damage",
    "75ff23 cbffff",
    "Blade cuts",
    "r",
    lambda x, y, r, a, t: sin(x + 2 * y * cos(t * 2) - 8 * t),
)
add(
    "Hanzo",
    "Damage",
    "36baff ffd44a",
    "Twin dragons",
    "",
    lambda x, y, r, a, t: sin(2 * y + 3 * sin(x * 0.72 - 4 * t)),
)
add(
    "Hudson",
    "Damage",
    "ffba33 23e6ff",
    "Pursuit",
    "r",
    lambda x, y, r, a, t: cos(x * 0.65 - 6 * t + 2 * cos(y * 1.3 + t)),
)
add(
    "Junkrat",
    "Damage",
    "ffad12 ff3d0c",
    "Ricochet",
    "r",
    lambda x, y, r, a, t: sin(
        hypot(x - 5 * cos(3 * t), y - 2 * abs(sin(t * 6))) * 2 + 4 * t
    ),
)
add(
    "Mei",
    "Damage",
    "68faff 4383ff",
    "Snowfall",
    "r",
    lambda x, y, r, a, t: cos(y * 1.6 - t * 3 + sin(7 * x) * 4),
)
add(
    "Pharah",
    "Damage",
    "236bff ffcd23",
    "Rocket ascent",
    "r",
    lambda x, y, r, a, t: sin(y * 1.8 + 7 * t + 2 * cos(x * 0.85)),
)
add(
    "Reaper",
    "Damage",
    "ff153f 9739ff",
    "Wraith",
    "",
    lambda x, y, r, a, t: cos(r + 3 * sin(a * 2 + t * 3) + 2 * t),
)
add(
    "Sojourn",
    "Damage",
    "ff3058 61f9ff",
    "Rail discharge",
    "r",
    lambda x, y, r, a, t: cos(x * 0.8 - 10 * t + 4 * abs(y)),
)
add(
    "Soldier: 76",
    "Damage",
    "3775ff ff343f",
    "Visor scan",
    "r",
    lambda x, y, r, a, t: cos(0.8 * x - 5 * sin(t * 2)),
)
add(
    "Sombra",
    "Damage",
    "b535ff 25ffe0",
    "Glitch grid",
    "r",
    lambda x, y, r, a, t: sin(4 * x + 7 * y + int(11 * t) * sin(x + y)),
)
add(
    "Symmetra",
    "Damage",
    "00edff ffd989",
    "Photon lattice",
    "r",
    lambda x, y, r, a, t: cos(2 * x + t * 3) * cos(y * 2 - 3 * t) * 1.6,
)
add(
    "Sierra",
    "Damage",
    "ff843b 67eaff",
    "Drone sweep",
    "r",
    lambda x, y, r, a, t: cos(x + sin(y + t * 3) * 2 + t * 5),
)
add(
    "Shion",
    "Damage",
    "ff2560 845aff",
    "Tiger stripes",
    "r",
    lambda x, y, r, a, t: sin(2.4 * x + sin(y * 0.8) * 3 + t * 6),
)
add(
    "Torbjörn",
    "Damage",
    "ff521d ffda35",
    "Forge sparks",
    "r12",
    lambda x, y, r, a, t: sin(y * 2 + 5 * t + sin(4 * x + t * 2) * 3),
)
add(
    "Tracer",
    "Damage",
    "ff9320 20f4ff",
    "Blink echoes",
    "r",
    lambda x, y, r, a, t: cos(x * 1.4 - 8 * t + 3 * int(2 * t)),
)
add(
    "Vendetta",
    "Damage",
    "ff243b ffc686",
    "Sword spiral",
    "",
    lambda x, y, r, a, t: sin(a + 1.6 * r - 7 * t + sin(y)),
)
add(
    "Venture",
    "Damage",
    "ffaf43 44f3ce",
    "Burrow",
    "",
    lambda x, y, r, a, t: sin(hypot(x, y - 3) * 2 + 5 * t + sin(x + t)),
)
add(
    "Widowmaker",
    "Damage",
    "9747ff ff247f",
    "Scope lock",
    "r",
    lambda x, y, r, a, t: cos(r * 1.8 + 6 * t),
)
add(
    "Ana",
    "Support",
    "488aff ffe290",
    "Biotic dart",
    "r",
    lambda x, y, r, a, t: cos(0.9 * x + 2 * y + 4 * t),
)
add(
    "Baptiste",
    "Support",
    "32faff ff8920",
    "Exo jump",
    "r",
    lambda x, y, r, a, t: cos(y * 1.5 + 5 * abs(sin(2 * t)) + 0.3 * x),
)
add(
    "Brigitte",
    "Support",
    "ff9524 ffe46a",
    "Shield bash",
    "",
    lambda x, y, r, a, t: sin(abs(x + 3) * 1.5 - t * 5 - y),
)
add(
    "Doctrine",
    "Support",
    "9b43ff ffc360",
    "Ritual",
    "r",
    lambda x, y, r, a, t: cos(4 * a + t * 3 + sin(r * 2)),
)
add(
    "Illari",
    "Support",
    "ffbc11 ff5726",
    "Solar flare",
    "r",
    lambda x, y, r, a, t: sin(r - 4 * t + cos(7 * a + t)),
)
add(
    "Jetpack Cat",
    "Support",
    "ffbf4a 50ebff",
    "Paw prints",
    "r",
    lambda x, y, r, a, t: cos(1.5 * x - 5 * t + 2 * sin(y * 2 + x)),
)
add(
    "Juno",
    "Support",
    "956bff 32fbff",
    "Orbital beam",
    "r",
    lambda x, y, r, a, t: cos(x - 4 * sin(t * 2) + sin(y * 2 + t)),
)
add(
    "Kiriko",
    "Support",
    "ff354b 47ffbe",
    "Fox path",
    "r",
    lambda x, y, r, a, t: sin(x - 6 * t + 2 * sin(y + t * 4)),
)
add(
    "Lifeweaver",
    "Support",
    "ff64ba fff195",
    "Lotus bloom",
    "r",
    lambda x, y, r, a, t: cos(r * 1.5 - 3 * t + 2 * cos(5 * a)),
)
add(
    "Lúcio",
    "Support",
    "92ff14 16ffe2",
    "Equalizer",
    "r",
    lambda x, y, r, a, t: cos(1.5 * y + 3 * sin(x + 4 * t) + sin(2 * x - t)),
)
add(
    "Mercy",
    "Support",
    "ffde44 ffffee",
    "Valkyrie",
    "r12",
    lambda x, y, r, a, t: cos(abs(x) * 0.85 + y * 1.45 - 4 * t),
)
add(
    "Mizuki",
    "Support",
    "2effd1 a763ff",
    "Moon tide",
    "r",
    lambda x, y, r, a, t: sin(r + sin(a + t) * 3 + t * 2),
)
add(
    "Moira",
    "Support",
    "b821ff ffd926",
    "Duality",
    "",
    lambda x, y, r, a, t: sin(x * 0.85 + 3 * t * (1 if x > 0 else -1) + y),
)
add(
    "Wuyang",
    "Support",
    "1bbaff 64ffe0",
    "Tidal surge",
    "r",
    lambda x, y, r, a, t: cos(1.6 * y + 2 * sin(0.6 * x - 3 * t) + t * 2),
)
add(
    "Zenyatta",
    "Support",
    "ffe047 4acaff",
    "Harmony orbit",
    "r",
    lambda x, y, r, a, t: sin(5 * a + 4 * t + r * 0.6),
)
rows = [
    "Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12",
    "` 1 2 3 4 5 6 7 8 9 0 - = Back Del",
    "Tab Q W E R T Y U I O P [ ] \\ Home",
    "Caps A S D F G H J K L ; ' Enter PgUp",
    "Shift Z X C V B N M , . / RShift ↑ PgDn",
    "Ctrl Win Alt Space AltGr Fn RCtrl ← ↓ →",
]
scans = [
    [1, *range(59, 69), 87, 88],
    [41, *range(2, 15), 0xE053],
    [*range(15, 28), 43, 0xE047],
    [58, *range(30, 41), 28, 0xE049],
    [42, *range(44, 54), 54, 0xE048, 0xE051],
    [29, 0xE05B, 56, 57, 0xE038, 0, 0xE01D, 0xE04B, 0xE050, 0xE04D],
]
layout = []
for j, row in enumerate(rows):
    pos = 0
    for k, s in zip(row.split(), scans[j], strict=True):
        w = {
            "Back": 2,
            "Tab": 1.5,
            "\\": 1.5,
            "Caps": 1.75,
            "Enter": 2.25,
            "Shift": 2.25,
            "RShift": 1.75,
            "Space": 6.25,
            "Ctrl": 1.25,
            "Win": 1.25,
            "Alt": 1.25,
        }.get(k, 1)
        if j == 0 and k in ("F1", "F5", "F9"):
            pos += 0.4
        x = pos + w / 2 - 8
        y = j - 2.5
        layout.append((k, s, pos, j, w, x, y, hypot(x, y), atan2(y, x)))
        pos += w

durations = {
    "Melee": 0.48,
    "Primary": 0.30,
    "Alternate": 0.55,
    "Q": 2.4,
    "Shift": 0.95,
    "E": 1.35,
}
import kit

kit.configure(heroes)


def frame(name, cfg, t, level, pressed="", age=99, vivid=100, static=False):
    colors = [bytes.fromhex(c[1:]) for c in cfg["colors"]]
    out = []
    action = pressed in durations and 0 <= age < durations[pressed]
    if "bindings" in cfg:
        highlights = {k for a0 in ("Q", "Shift", "E") for k in cfg["bindings"][a0]} | {
            "R",
            "Alt",
        }
    else:
        highlights = order_keys
    base = bytes.fromhex(cfg["base"][1:])
    if action:
        if pressed in ("Primary", "Alternate", "Melee"):
            u = age / durations[pressed]
            for k, _, _, _, _, x, y, r, a in layout:
                if static:
                    back = (
                        colors[1]
                        if k in highlights and k in cfg["keys"]
                        else colors[0]
                        if k in kit.movement and k in cfg["keys"]
                        else base
                    )
                else:
                    p = 0.5 + 0.5 * fields[name](x, y, r, a, t)
                    back = [
                        (v * p + w * (1 - p)) * (0.2 + 0.65 * abs(2 * p - 1))
                        if level
                        else (w if k in cfg["keys"] else 0)
                        for v, w in zip(*colors)
                    ]
                if pressed == "Melee":
                    d = x + 1.65 * y + 9 - 19 * u
                    intensity = exp(-((d / 2.1) ** 2))
                    color = [v * 0.58 + 107 for v in colors[1]]
                elif pressed == "Primary":
                    d = x - 7 + 16 * u
                    intensity = exp(-((d / 2.8) ** 2) - (y / 2.2) ** 2)
                    color = colors[0]
                else:
                    d = hypot(x - 4, y) - 12 * u
                    intensity = exp(-((d / 1.6) ** 2))
                    color = colors[1]
                weight = (
                    intensity
                    * min(1, (1 - u) * 5)
                    * (0.87 + 0.13 * fields[name](x, y, r, a, t))
                )
                out.append(
                    [
                        round(max(0, min(255, v * (1 - weight) + w * weight)))
                        for v, w in zip(back, color)
                    ]
                )
            return out
        if cfg["swap"] and pressed != "Q":
            pressed = "E" if pressed == "Shift" else "Shift"
        label, m, n = cfg["kit"][pressed]
        u = age / durations[pressed]
        envelope = min(1, (1 - u) * 7)
    for k, _, _, _, _, x, y, r, a in layout:
        f = fields[name](x, y, r, a, t)
        if static:
            rgb = (
                colors[1]
                if k in highlights and k in cfg["keys"]
                else colors[0]
                if k in kit.movement and k in cfg["keys"]
                else base
            )
        else:
            mix = max(0, min(1, 0.5 + 1.7 * f))
            power = level * (0.32 + 0.68 * min(1, abs(f) * 1.23))
            if k in cfg["keys"]:
                power = max(power, 1 - 0.24 * level)
                if level < 0.3:
                    mix = 0 if k in kit.movement else 1
            rgb = [((1 - mix) * v + mix * w) * power for v, w in zip(*colors)]
            peak = max(rgb) or 1
            rgb = [
                (v / peak) ** (1 + 0.45 * vivid / 100)
                * (peak + (255 * power - peak) * vivid / 100)
                for v in rgb
            ]
        if action:
            edge = max(0, min(1, kit.mask(m, n, u, x, y, r, a)))
            texture = max(0, min(1, 0.5 + 0.55 * f))
            light = 0 if m == "blackout" and r < 10 * u - 1 else 0.09 + 0.24 * texture
            trail = [light * (v * texture + w * (1 - texture)) for v, w in zip(*colors)]
            target = [
                min(255, (1 - edge) * c + edge * (0.86 * w + 0.14 * v + 36 * edge**4))
                for c, v, w in zip(trail, *colors)
            ]
            rgb = [(1 - envelope) * v + envelope * w for v, w in zip(rgb, target)]
        out.append([round(max(0, min(255, v))) for v in rgb])
    return out


order_keys = {"Alt", "Shift", "E", "Q", "R"}


def norm(s):
    return "".join(
        c
        for c in unicodedata.normalize("NFKD", s.upper())
        if c.isascii() and c.isalnum()
    )


names = {norm(h): h for h in heroes}


def read_name(lines):
    found = {
        names[norm(txt)]
        for _, txt, p in lines or []
        if p >= 0.77 and norm(txt) in names
    }
    return next(iter(found)) if len(found) == 1 else None


def feature(img):
    from PIL import Image

    g = np.array(
        img.convert("L").resize((32, 32), Image.Resampling.BILINEAR), dtype=float
    )
    if g.std() < 12:
        return None
    g -= g.mean()
    return g.flatten() / np.linalg.norm(g)


def match(v, templates):
    if v is None or not templates:
        return None, 0
    scores = sorted(
        [(float(np.dot(v, w)), h) for h, w in templates.items()], reverse=True
    )
    s, h = scores[0]
    return (
        h if s > 0.83 and (len(scores) == 1 or s - scores[1][0] > 0.065) else None
    ), s
