from engine import *
from PIL import Image

assert len(heroes) == 55
shapes = set()
for h, c in heroes.items():
    idle = frame(h, c, 0, 0)
    assert {k[0] for k, rgb in zip(layout, idle) if max(rgb)} == set(c["keys"])
    values = [
        tuple(max(rgb) for rgb in frame(h, dict(c, colors=["#ffffff"] * 2), i / 10, 1))
        for i in range(25)
    ]
    assert len(set(values)) >= 20 and tuple(values) not in shapes, h
    shapes.add(tuple(values))
    assert read_name([(None, h.upper(), 0.93)]) == h
    assert all(0 <= v <= 255 for row in frame(h, c, 1, 1, "Q", 0.5) for v in row)
rng = np.random.default_rng(42)
samples = {
    h: feature(Image.fromarray(rng.integers(0, 255, (64, 64), dtype=np.uint8)))
    for h in heroes
}
for h, v in samples.items():
    assert match(v, samples)[0] == h
assert match(v, dict(A=v, B=v))[0] is None
assert feature(Image.new("RGB", (60, 60))) is None
assert read_name([(None, "ANA", 0.9), (None, "MEI", 0.9)]) is None
print(
    "55 profiles passed, including unique motion, idle masks, name lookup and synthetic portrait tests"
)

# Confirm the physical left Alt position in both resting modes, including profile resets.
alt = next(i for i, row in enumerate(layout) if row[0] == "Alt")
for name, c in heroes.items():
    assert "Alt" in c["keys"] and "F" not in c["keys"]
    assert frame(name, c, 0, 0, static=True)[alt] == list(
        bytes.fromhex(c["colors"][1][1:])
    )
    assert max(frame(name, c, 0, 0)[alt]) > 0
print("Perk indicator verified on all heroes")
