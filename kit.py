# Shift, E and ultimate. Each cue has a motion family, count and duration.
DATA = """Propulsors:jet2 Fusion_Repeater:stream6 Limit_Break:blade1
Boosters:jet3 Micro_Missiles:rain8 Self-Destruct:bomb1
Sonic_Repulsors:ring2 Crystal_Charge:star4 Panopticon:cage4
Seismic_Slam:slam1 Power_Block:wall2 Meteor_Strike:drop1
Violent_Leap:leap2 Jagged_Wall:spike6 Downpour:rain9
Commanding_Shout:ring3 Carnage:blade2 Rampage:spin3
Overrun:run2 Cardiac_Overdrive:heart3 Cage_Fight:cage6
Fortify:armor3 Javelin_Spin:spin5 Terra_Surge:pull3
Nemesis_Form:armor4 Ravenous_Vortex:pull2 Annihilation:orbit6
Charge:run1 Fire_Strike:blade3 Earthshatter:slam5
Chain_Hook:hook1 Take_a_Breather:heart2 Whole_Hog:stream9
Kinetic_Grasp:pull4 Accretion:rock1 Gravitic_Flux:lift1
Jump_Pack:leap1 Barrier_Projector:dome2 Primal_Rage:smash6
Roll:wheel1 Adaptive_Shield:dome4 Minefield:mines8
Particle_Barrier:dome1 Projected_Barrier:dome3 Graviton_Surge:pull6
Inferno_Rush:jet4 Dancing_Blaze:spin4 Vermillion_Ascent:flare5
Coach_Gun:recoil2 Dynamite:fuse1 B.O.B.:run6
Reconfigure:armor6 Tactical_Grenade:bounce1 Artillery:drop3
Combat_Roll:wheel2 Flashbang:flash1 Deadeye:lock6
Flight:wings3 Focusing_Beam:beam1 Duplicate:mirror2
Siphon_Blaster:stream3 Cyber_Frag:bounce2 Override_Protocol:rain4
Quick_Dash:jet1 Updraft:rise2 Bola_Shot:hook3
Swift_Strike:blade4 Deflect:mirror3 Dragonblade:slash5
Sonic_Arrow:scan2 Storm_Arrows:stream5 Dragonstrike:dragon2
High_Line:hook2 Roughhouse:recoil1 Lights_Out:blackout1
Concussion_Mine:drop2 Steel_Trap:trap2 RIP-Tire:wheel3
Cryo-Freeze:ice1 Ice_Wall:spike5 Blizzard:snow7
Jump_Jet:rise3 Concussive_Blast:ring1 Barrage:rain12
Wraith_Form:smoke2 Shadow_Step:blink2 Death_Blossom:spin8
Power_Slide:run3 Disruptor_Shot:orbit4 Overclock:beam5
Sprint:run5 Biotic_Field:heart4 Tactical_Visor:lock4
Cyberspace:grid3 Translocator:blink4 EMP:grid8
Sentry_Turret:mines3 Teleporter:portal2 Photon_Barrier:wall1
Anchor_Drone:hook4 Tremor_Charge:slam2 Trailblazer:rain6
Evade:blink1 Joyride:wheel4 Satsuriku_Spree:run3
Deploy_Turret:mines1 Overload:armor5 Molten_Core:lava7
Blink:blink3 Recall:reverse3 Pulse_Bomb:fuse3
Whirlwind_Dash:spin2 Soaring_Slice:leap3 Sundering_Blade:slash1
Burrow:dig2 Drill_Dash:spin6 Tectonic_Shock:slam4
Grappling_Hook:hook5 Venom_Mine:mines2 Infra-Sight:scan5
Sleep_Dart:dart1 Biotic_Grenade:bounce3 Nano_Boost:bolt5
Regenerative_Burst:heart5 Immortality_Field:dome5 Amplification_Matrix:wall3
Whip_Shot:hook6 Repair_Pack:dart2 Rally:armor8
Shrouded_Momentum:smoke3 Invigorating_Drones:orbit3 Deliverance:swarm9
Outburst:flare2 Healing_Pylon:star3 Captive_Sun:flare9
Lifeline:hook7 Purr:heart6 Catnapper:lift2
Glide_Boost:wings2 Hyper_Ring:portal1 Orbital_Ray:beam2
Swift_Step:blink5 Protection_Suzu:flash3 Kitsune_Rush:road5
Petal_Platform:rise5 Life_Grip:reverse1 Tree_of_Life:tree5
Crossfade:mirror1 Amp_It_Up:music4 Sound_Barrier:music8
Guardian_Angel:wings1 Resurrect:rise1 Valkyrie:wings6
Katashiro_Return:reverse2 Binding_Chain:hook8 Kekkai_Sanctuary:cage3
Fade:smoke1 Biotic_Orb:bounce4 Coalescence:beam3
Rushing_Torrent:wave2 Guardian_Wave:wave3 Tidal_Blast:wave6
Orb_of_Harmony:orbit1 Orb_of_Discord:orbit2 Transcendence:star8"""
from math import sin, cos, exp, pi, hypot, atan2
import re

order = ("Shift", "E", "Q")
movement = {"W", "A", "S", "D", "Space", "Ctrl"}
no_reload = {
    "D.Mon",
    "D.Va",
    "Doomfist",
    "Orisa",
    "Reinhardt",
    "Sigma",
    "Hanzo",
    "Vendetta",
    "Brigitte",
    "Moira",
    "Mercy",
}


def configure(heroes):
    for (name, o), row in zip(heroes.items(), DATA.splitlines(), strict=True):
        o["kit"] = {}
        o["keys"].append("Alt")
        for key, entry in zip(order, row.split(), strict=True):
            label, pattern = entry.split(":")
            family, n = re.fullmatch(r"([a-z]+)([0-9]+)", pattern).groups()
            o["kit"][key] = [label.replace("_", " "), family, int(n)]
        o["keys"] = [
            k
            for k in o["keys"]
            if k != "F"
            and (k != "E" or name not in ("Bastion", "Venture"))
            and (k != "R" or name not in no_reload)
        ]
        o["mouse"] = ["Shift", "E"]
        o["swap"] = False
        o["base"] = harmony(o["colors"])
        if name == "Sombra":
            o["role"] = "Support"


def mask(m, n, u, x, y, r, a):
    X = x + 8
    Y = y + 3

    def band(d, w=1):
        return exp(-((d / w) ** 2))

    def cyc(t):
        return t % 1

    def point(dx, dy, w=1.4):
        return band(hypot(dx, dy), w)

    z = 2 * pi * u
    j = cyc(u * n)
    if m == "jet":
        return band(X - u * 18 + abs(y) * 1.5, 2) * (0.6 + 0.4 * cos(y * n))
    if m == "stream":
        return band(y - 1.6 * sin(z * n + x), 0.8) * (0.5 + 0.5 * cos(2 * x - z * n))
    if m == "blade":
        return band(X - 17 * u + y * (n - 2.5), 1.1)
    if m == "rain":
        return band(Y - 8 * cyc(u * 2 + sin(x * n) * 0.35), 1) * (
            0.65 + 0.35 * cos(x * 3 + n * u)
        )
    if m == "bomb":
        return band(r - 1 + u, 0.8) if u < 0.56 else band(r - 22 * (u - 0.56), 2.6)
    if m == "ring":
        return band((r - 12 * u + 3 / n) % (6 / n) - 3 / n, 1.4 / n)
    if m == "star":
        return band(sin(n * a / 2 - z) * r, 1.15) * band(r - 5 * sin(pi * u), 3)
    if m == "cage":
        return band(max(abs(x) * 0.5, abs(y)) - 3 * (1 - u), 0.64) * (
            0.7 + 0.3 * cos(n * a)
        )
    if m == "slam":
        return band(X - 18 * u, 2) * (0.5 + 0.5 * cos(n * x + y * 2))
    if m == "wall":
        return band(x - (n - 2) * 3, 0.85 + u) * band(y, 1 + 6 * u)
    if m == "drop":
        return point(
            x - 5 * sin(int(u * n) * 4),
            Y - 5 * min(1, j * 1.6),
            1 + 6 * max(0, j - 0.57),
        )
    if m == "leap":
        return point(X - 16 * u, Y - 5 + 4 * sin(pi * u), 1.6) + band(
            hypot(x - 6, y - 2) - 20 * (u - 0.75), 0.7
        ) * (u > 0.75)
    if m == "spike":
        return band(Y - 6 + u * (6 + 1.4 * cos(x * n)), 1.6)
    if m == "spin":
        return band(sin(n * a * 0.5 - z * 1.7 + r * 0.36) * r, 1.45)
    if m == "run":
        return band(X - 18 * cyc(u * (3 if n == 3 else 1)), 2) * (
            0.7 + 0.3 * cos(n * y + z)
        )
    if m == "heart":
        return band(r - 4 * j, 1.4) + 0.55 * band(min(abs(x), abs(y)), 0.65)
    if m == "armor":
        return band(abs(x) - 8 + 8 * u, 2) + 0.55 * band(sin(n * x) * y, 0.75) * u
    if m == "pull":
        return band(r - 9 + 9 * u + sin(a * n + z), 1.45)
    if m == "orbit":
        return band(r - 3 - sin(z), 1.25) * (0.6 + 0.4 * cos(a * n - z * 2))
    if m == "hook":
        return band(y + sin(X * 0.28) * n * 0.3, 1) * (
            (X < 16 * sin(pi * u)) * 0.45 + band(X - 16 * sin(pi * u), 1.2)
        )
    if m == "rock":
        return point(X - 16 * u, y + sin(pi * u), 0.8 + 2 * u)
    if m == "lift":
        return band(Y - 5 + 4.8 * sin(pi * u) ** 0.45, 1.3) * band(x, 5)
    if m == "dome":
        return band(
            hypot(x - (n == 3) * 4, y) - min(3.1, 10 * u) + 0.25 * sin(n * z), 1
        )
    if m == "smash":
        return point(x - 5 * cos(pi * int(n * u)), y, 1 + 4 * j)
    if m == "wheel":
        return band(hypot(X - 16 * u, y) - 2, 0.9) * (
            0.65 + 0.35 * sin(n * atan2(y, X - 16 * u) + z * 3)
        )
    if m == "mines":
        return max(
            point(x - 6 * sin(i * 7), y - 2 * cos(i * 4), 0.6 + u)
            for i in range(1, 2 + int(u * n))
        )
    if m == "flare":
        return band(r - 9 * u, 2) * (0.7 + 0.3 * cos(a * n + z))
    if m == "recoil":
        return band(X - 8 + 8 * u, 1.5) + band(y, 1 + u) * band(X - 9 - 9 * u, 2)
    if m == "fuse":
        return point(x, y, 0.9 + 1.3 * j) if u < 0.65 else band(r - 25 * (u - 0.65), 2)
    if m == "bounce":
        return point(X - 16 * u, Y - 5 + 4.6 * abs(sin(pi * n * u)), 1.65)
    if m == "flash":
        return band(r - 7 * j, 2.4)
    if m == "lock":
        return band(min(abs(x - 7 + 14 * u), abs(y - 2 * sin(z * n))), 0.66)
    if m == "wings":
        return band(Y - 5 + abs(x) * 0.58 + sin(z * n) * 1.5, 1.25)
    if m == "beam":
        return (
            band(x - 6 * sin(z), 1.4)
            if n == 2
            else band(y - sin(z * n + x * 0.3), 1) * (0.7 + 0.3 * cos(x - z * n))
        )
    if m == "mirror":
        return band(abs(x) - 8 * abs(cos(pi * u)), 1.4)
    if m == "rise":
        return band(Y - 6 + 7 * u + cos(x * n) * 0.65, 1.25)
    if m == "slash":
        return band(y + (-1) ** int(n * u) * x * 0.45 - 6 * j + 3, 0.94)
    if m == "scan":
        return band(X - 16 * u, 1.3) + 0.55 * band(cos(r * n - z * 2), 0.36)
    if m == "dragon":
        return band(abs(y) - abs(2 * sin(x * 0.6 - z)), 0.9) * band(X - 16 * u, 5)
    if m == "blackout":
        return band(r - 10 * u, 1.2)
    if m == "trap":
        return band(abs(x) - 7 * max(0, 1 - 2 * u), 1)
    if m == "ice":
        return band(max(abs(x) * 0.6, abs(y)) - 3 * sin(pi * u), 0.86)
    if m == "snow":
        return band(Y - 7 * cyc(2 * u + sin(x * 7)), 0.8)
    if m == "smoke":
        return band(y - 2 * sin(x * 0.6 + z * n), 1.6)
    if m == "blink":
        return band(X - 3 - 5 * int(u * 3), 1.8) * (0.55 + 0.45 * cos(z * 3))
    if m == "grid":
        return float(sin(int(X) * 41 + int(Y) * 21 + int(u * n * 2)) > 0.15)
    if m == "portal":
        return band(hypot(abs(x) - 5, y) - 2 * abs(sin(z)), 0.9)
    if m == "lava":
        return band(Y - 6 + 5 * u + sin(2 * x + z), 2.2)
    if m == "reverse":
        return band(X - 16 * sin(pi * u), 1.7)
    if m == "dig":
        return point(X - 16 * u, Y - 6 * sin(pi * u), 1.7)
    if m == "dart":
        return point(X - 16 * u, y + 0.6 * sin(z * n), 1.3)
    if m == "bolt":
        return band(y - 1.8 * sin(2 * x + z * n), 0.9)
    if m == "swarm":
        return max(
            point(X - 16 * u + sin(z + i) * 2, y - 2 * cos(i * 7 + z), 0.8)
            for i in range(n)
        )
    if m == "road":
        return band(abs(y) - 1.5, 0.9) * (0.55 + 0.45 * cos(x - z * 3))
    if m == "tree":
        return band(x, 1) * (Y > 6 - 8 * u) + band(hypot(x, y + 1.5) - 5 * u, 1.4)
    if m == "music":
        return band(Y - 3 - 2 * sin(x * 0.8 + z * n / 2), 1.15)
    if m == "wave":
        return band(y - 2 * sin(x * 0.55 - z * n * 0.5), 1.2)
    raise ValueError(m)


def harmony(colors):
    import colorsys

    def hue(c):
        return colorsys.rgb_to_hsv(*(v / 255 for v in bytes.fromhex(c[1:])))

    h, s, v = hue(colors[0])
    j, a, _ = hue(colors[1])
    if s < 0.08:
        h = j
    # Prefer the complementary split with most separation from both existing hues.
    wheel = lambda x, y: abs((x - y + 0.5) % 1 - 0.5)
    k = max(
        [(h + d) % 1 for d in (0.33, -0.33, 0.23, -0.23, 0.46)],
        key=lambda x: min(wheel(x, h), wheel(x, j) if a > 0.1 else 1),
    )
    return "#" + "".join(
        "%02x" % round(255 * c) for c in colorsys.hsv_to_rgb(k, 0.81, 0.48)
    )
