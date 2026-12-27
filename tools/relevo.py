#!/usr/bin/env python3
"""Desenha o relevo real de "Onde a história acontece" e projeta os traçados.

Lê uma base de `page/lugares.json` (câmera, pontos, estradas e muralhas em latitude e
longitude), baixa a altitude (Terrain Tiles, bucket público da AWS) e a imagem de satélite
(Copernicus Sentinel-2, bucket público `sentinel-cogs`), e grava:

  docs/media/<base>_escuro.jpg   o relevo no tema escuro
  docs/media/<base>_claro.jpg    o relevo no tema claro
  docs/media/<base>_hoje.jpg     o satélite sobre o mesmo relevo
  page/lugares.json              o campo `xy` (em %) de cada ponto e traçado

Só roda quando se cria ou se muda um lugar, nunca toda semana. Leva menos de um minuto.

Uso:  python3 tools/relevo.py atica [--sem-imagens] [--libs PASTA]
Precisa de numpy, Pillow e, para o satélite, rasterio.
"""
import argparse
import concurrent.futures as cf
import io
import json
import math
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
LUGARES = ROOT / "page" / "lugares.json"
MIDIA = ROOT / "docs" / "media"
Z, OW, OH, CORTE, SAIDA = 12, 2000, 2000, (80, 1400), (1400, 924)
N = 2 ** Z


def tx(lon):
    return (lon + 180) / 360 * N


def ty(lat):
    return (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N


class Terreno:
    def __init__(self, np, Image, b):
        self.np = np
        o, l, s, n = b["caixa"]
        self.xs = range(int(tx(o)), int(tx(l)) + 1)
        self.ys = range(int(ty(n)), int(ty(s)) + 1)
        self.M = np.zeros((len(self.ys) * 256, len(self.xs) * 256))

        def baixa(c):
            u = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{c[0]}/{c[1]}.png"
            im = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=60).read())).convert("RGB")
            return c, np.asarray(im).astype(float)
        with cf.ThreadPoolExecutor(8) as ex:
            for (x, y), a in ex.map(baixa, [(x, y) for x in self.xs for y in self.ys]):
                i, j = (y - self.ys[0]) * 256, (x - self.xs[0]) * 256
                self.M[i:i + 256, j:j + 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        k = b["camera"]
        self.m = 156543 * math.cos(math.radians(k["lat"])) / N          # metros por pixel
        self.H, self.ex = np.clip(self.M, 0, None), k["exagero"]
        self.cx, self.cy = self.px(k["lon"]), self.py(k["lat"])
        self.alt, self.f, self.pit = k["altura"] / self.m, OW * 1.02, math.radians(k["inclinacao"])

    def px(self, lon):
        return (tx(lon) - self.xs[0]) * 256

    def py(self, lat):
        return (ty(lat) - self.ys[0]) * 256

    def xy(self, lat, lon, folga=0):
        """Posição na imagem final, em % da largura e da altura."""
        x, y = self.px(lon), self.py(lat)
        dy, dz = self.cy - y, (self.H[int(y), int(x)] + folga) * self.ex / self.m - self.alt
        d = dy * math.cos(self.pit) - dz * math.sin(self.pit)
        v = dy * math.sin(self.pit) + dz * math.cos(self.pit)
        sx, sy = OW / 2 + self.f * (x - self.cx) / d, OH * .40 - self.f * v / d
        return [round(sx / OW * 100, 1), round((sy - CORTE[0]) / (CORTE[1] - CORTE[0]) * 100, 1)]

    def linha(self, pts, passos=7):
        out = []
        for (a, b), (c, d) in zip(pts, pts[1:]):
            out += [self.xy(a + (c - a) * i / passos, b + (d - b) * i / passos, 15) for i in range(passos)]
        return out + [self.xy(*pts[-1], 15)]

    def luz(self):
        np = self.np
        gy, gx = np.gradient(self.H * self.ex / self.m)
        L = np.array([-.62, -.38, .69])                                  # luz baixa, do noroeste
        L /= np.linalg.norm(L)
        return np.clip((-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(gx ** 2 + gy ** 2 + 1), 0, 1)

    def pinta(self, escuro):
        np = self.np
        cores = (((66, 42, 30), (168, 92, 52), (255, 206, 160), (20, 17, 17), (16, 11, 9)) if escuro else
                 ((233, 214, 196), (214, 150, 108), (255, 246, 236), (226, 222, 219), (120, 72, 44)))
        c0, c1, c2, mar, som = [np.array(v, float) for v in cores]
        mist = lambda a, b, t: a + (b - a) * t[..., None]
        t = np.clip(self.H / 1250, 0, 1) ** .62
        b = mist(mist(c0, c1, np.clip(t * 1.7, 0, 1)), c2, np.clip((t - .55) * 1.6, 0, 1))
        s = np.clip((self.luz() - .12) / .78, 0, 1) ** 1.15
        k = (.12 + 1.02 * s) if escuro else (.42 + .62 * s)
        im = som + (b - som) * k[..., None]
        a = np.clip((1.5 - self.M) / 2.5, 0, 1)[..., None]
        return np.clip(im * (1 - a) + mar * a, 0, 255)

    def rende(self, im):
        """Perspectiva por colunas, de perto para longe; cada coluna guarda o horizonte já coberto."""
        np = self.np
        out = np.full((OH, OW, 3), np.nan)
        topo, col, k = np.full(OW, OH, float), np.arange(OW), im.shape[0] // self.M.shape[0]
        larg = self.M.shape[1]
        for dy in np.arange(max(5.6, self.cy - self.M.shape[0] + 2), self.cy - 1, .6):
            y = self.cy - dy
            if y >= self.M.shape[0] - 1:
                continue
            x = self.cx + (col - OW / 2) * (dy * math.cos(self.pit) + self.alt * math.sin(self.pit)) / self.f
            ok, xi = (x >= 1) & (x < larg - 2), np.clip(x, 1, larg - 2)
            x0, y0 = xi.astype(int), int(y)
            fx = xi - x0
            dz = (self.H[y0, x0] * (1 - fx) + self.H[y0, x0 + 1] * fx) * self.ex / self.m - self.alt
            sy = OH * .40 - self.f * (dy * math.sin(self.pit) + dz * math.cos(self.pit)) / (
                dy * math.cos(self.pit) - dz * math.sin(self.pit))
            yk, xk = y * k, xi * k
            a0, b0 = min(int(yk), im.shape[0] - 2), np.clip(xk.astype(int), 0, im.shape[1] - 2)
            fy, gx = yk - a0, (xk - b0)[:, None]
            c = ((im[a0, b0] * (1 - gx) + im[a0, b0 + 1] * gx) * (1 - fy)
                 + (im[a0 + 1, b0] * (1 - gx) + im[a0 + 1, b0 + 1] * gx) * fy)
            for i in np.nonzero(ok & (sy < topo))[0]:
                de, ate = max(0, int(sy[i])), int(min(topo[i], OH))
                if ate > de:
                    out[de:ate, i] = c[i]
                topo[i] = min(topo[i], sy[i])
        return out


def satelite(np, t: Terreno, cena: str):
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.transform import from_origin
    from rasterio.vrt import WarpedVRT
    R = 20037508.342789244
    res = 2 * R / N / 512
    T = from_origin(-R + t.xs[0] * 2 * R / N, R - t.ys[0] * 2 * R / N, res, res)
    zona, faixa, quad = cena.split("_")[1][:2], cena.split("_")[1][2], cena.split("_")[1][3:]
    d = cena.split("_")[2]
    u = (f"https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{zona}/{faixa}/{quad}/"
         f"{d[:4]}/{int(d[4:6])}/{cena}/TCI.tif")
    with rasterio.open(u) as s, WarpedVRT(s, crs="EPSG:3857", transform=T, width=len(t.xs) * 512,
                                          height=len(t.ys) * 512, resampling=Resampling.bilinear) as v:
        a = v.read().transpose(1, 2, 0).astype(float) / 255
    s = np.kron(np.clip(.72 + .5 * (t.luz() - .62), .45, 1.12), np.ones((2, 2)))[..., None]
    return (((np.clip(a * .94, 0, 1) * s - .5) * 1.08 + .5).clip(0, 1)) * 255


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("base")
    p.add_argument("--sem-imagens", action="store_true", help="só recalcula as posições")
    p.add_argument("--libs", help="pasta com pacotes Python a acrescentar ao sys.path")
    a = p.parse_args()
    import numpy as np
    from PIL import Image
    if a.libs:
        sys.path.append(a.libs)
    todos = json.loads(LUGARES.read_text(encoding="utf-8"))
    b = todos[a.base]
    t = Terreno(np, Image, b)
    for q in b["pontos"]:
        q["xy"] = t.xy(*q["geo"])
    for q in b["tracos"]:
        q["xy"] = t.linha(q["geo"], q.get("passos", 7))
    txt = json.dumps(todos, ensure_ascii=False, indent=1)
    # listas de números numa linha só, para o arquivo continuar legível
    import re
    txt = re.sub(r"\[\s+(-?[\d.]+),\s+(-?[\d.]+)\s+\]", r"[\1, \2]", txt)
    txt = re.sub(r"\],\s+\[(?=-?\d)", "], [", txt)
    LUGARES.write_text(txt + "\n", encoding="utf-8")
    if not a.sem_imagens:
        for nome, im, fundo in (("escuro", t.pinta(True), (12, 10, 9)), ("claro", t.pinta(False), (255,) * 3),
                                ("hoje", satelite(np, t, b["satelite"]), (12, 10, 9))):
            o, fundo = t.rende(im), np.array(fundo, float)
            o[np.isnan(o[..., 0])] = fundo
            nevoa = np.clip((.24 - np.linspace(0, 1, OH)[:, None, None]) / .20, 0, 1) ** 1.3 * .9
            o = o * (1 - nevoa) + fundo * nevoa
            Image.fromarray(o.clip(0, 255).astype("uint8")).crop((0, CORTE[0], OW, CORTE[1])).resize(
                SAIDA, Image.LANCZOS).save(MIDIA / f"{a.base}_{nome}.jpg", quality=84)
            print(f"docs/media/{a.base}_{nome}.jpg", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
