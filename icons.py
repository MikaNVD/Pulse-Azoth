from pathlib import Path
import cv2, numpy as np, json
from PIL import Image
from engine import norm, names, heroes


def vector(a):
    t = a.astype(np.float32).reshape(-1)
    t -= t.mean()
    return t / max(1e-6, float(np.linalg.norm(t)))


def shape(a):
    y, x = np.where(a > 0)
    if len(x) < 18:
        return
    q = a[y.min() : y.max() + 1, x.min() : x.max() + 1]
    h, w = q.shape
    if min(h, w) < 6:
        return
    return vector(cv2.resize(q, (26, 26), interpolation=cv2.INTER_AREA))


def face(a):
    v = cv2.resize(a, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
    return vector(v[5:26, 9:23])


def build():
    # Offline maintainer utility only. Normal installations load the bundled descriptors.
    # No player captures or personal skin vectors belong in this training set.
    root = Path("reference-data")
    roster = json.loads((root / "roster.json").read_text(encoding="utf8"))
    tile = []
    keys = []
    facekeys = []
    faces = []
    for row in roster:
        h = names[norm(row["name"])]
        for p in (root / "assets" / row["key"]).glob("ability*.png"):
            im = np.array(Image.open(p).convert("RGBA"))
            a = ((im[:, :, 3] > 100) & (im[:, :, :3].max(2) > 150)).astype(
                "uint8"
            ) * 255
            for angle in (-6, 0, 6):
                H, W = a.shape
                z = shape(
                    cv2.warpAffine(
                        a,
                        cv2.getRotationMatrix2D((W / 2, H / 2), angle, 0.87),
                        (W, H),
                        flags=cv2.INTER_NEAREST,
                    )
                )
                if z is not None:
                    tile.append(z)
                    keys.append(h)
    for p in list(Path("refs").glob("*/*.png")) + list(
        (root / "assets").glob("*/portrait.png")
    ):
        h = names.get(norm(p.parent.name if p.name == "portrait.png" else p.stem))
        if not h:
            continue
        im = Image.open(p).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        for size in (26, 31, 37):
            f = Image.new("L", (32, 32), 72)
            w = round(size * im.width / im.height)
            i = im.resize((w, size))
            f.paste(
                i.convert("L"), ((32 - w) // 2, (32 - size) // 2), i.getchannel("A")
            )
            faces.append(face(np.array(f)))
            facekeys.append(h)
    print(len(tile), len(set(keys)), len(faces), len(set(facekeys)))
    np.savez_compressed(
        "icons.npz", tile=tile, keys=keys, faces=faces, facekeys=facekeys
    )


class Detector:
    def __init__(self):
        d = np.load("icons.npz")
        self.tile = d["tile"]
        self.keys = d["keys"].tolist()
        self.faces = d["faces"]
        self.facekeys = d["facekeys"].tolist()
        self.cache = (
            Path(__import__("os").environ["LOCALAPPDATA"]) / "PulseAzoth/skins.json"
        )
        self.extra = json.loads(self.cache.read_text()) if self.cache.exists() else {}

    def portrait(self, img):
        v = face(np.asarray(img.convert("L")))
        rank = {}
        for h, s in zip(self.facekeys, np.einsum("ij,j->i", self.faces, v)):
            rank[h] = max(rank.get(h, 0), float(s))
        for h, vs in self.extra.items():
            if vs:
                rank[h] = max(
                    rank.get(h, 0), float(np.max(np.asarray(vs, dtype=np.float32) @ v))
                )
        a, b = sorted(rank, key=rank.get, reverse=True)[:2]
        return (a if rank[a] > 0.84 and rank[a] - rank[b] > 0.07 else None), rank[a]

    def remember(self, h, img):
        v = face(np.asarray(img.convert("L")))
        vs = self.extra.setdefault(h, [])
        if not vs or max(np.asarray(vs) @ v) < 0.84:
            vs.append(v.round(5).tolist())
            del vs[:-16]
            tmp = self.cache.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.extra))
            tmp.replace(self.cache)

    def tiles(self, im):
        a = np.array(im.convert("L"))
        if a.shape != (240, 588):
            a = cv2.resize(a, (588, 240))
        crops = []
        centers = []
        for threshold in (216, 246):
            bright = (a > threshold).astype("uint8")
            for c in cv2.findContours(
                bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )[0]:
                x, y, w, h = cv2.boundingRect(c)
                if not (43 < w < 92 and 43 < h < 122 and 0 <= x < 396):
                    continue
                region = bright[y : y + h, x : x + w]
                rows = np.where(region.sum(1) > w * 0.63)[0]
                if not len(rows):
                    continue
                cy = int(y + (rows[0] + rows[-1]) / 2)
                if not 60 <= cy <= 165:
                    continue
                cx = x + w // 2
                for rad in (24, 27, 21, 30):
                    patch = a[cy - rad : cy + rad, cx - rad : cx + rad]
                    if patch.size < 800 or (patch > 205).mean() < 0.35:
                        continue
                    for cut in (142, 201):
                        z = shape((patch < cut).astype("uint8") * 255)
                        if z is not None:
                            crops.append(z)
                            centers.append(cx)
        # Keep the last hero when there is no clear tile or two heroes score similarly.
        if not crops:
            return None, 0, []
        scores = cv2.gemm(np.array(crops), self.tile, 1, None, 0, flags=cv2.GEMM_2_T)
        peaks = {}
        for i, row in enumerate(scores):
            for j in np.argpartition(row, -10)[-10:]:
                v = float(row[j])
                hero = self.keys[j]
                if v < 0.52:
                    continue
                peak = peaks.setdefault(hero, {})
                token = (round(centers[i] / 40), j // 3)
                peak[token] = max(peak.get(token, 0), v)
        rank = []
        for h, items in peaks.items():
            pairs = sorted(items.items(), key=lambda kv: -kv[1])
            (x, k), s = pairs[0]
            other = max(
                [v for (dx, dk), v in pairs if abs(x - dx) > 1 and k != dk] + [0]
            )
            rank.append((s + 0.4 * other, h, s, other))
        rank.sort(reverse=True)
        if not rank:
            return None, 0, []
        top, h, s, other = rank[0]
        safe = (s > 0.83 or (s > 0.685 and other > 0.62)) and (
            len(rank) == 1 or top - rank[1][0] > 0.065
        )
        return h if safe else None, s, rank[:3]


if __name__ == "__main__":
    build()
