#!/usr/bin/env python3
"""Baixa uma foto livre para docs/media/ e imprime a entrada de `media.photos`.

Duas fontes, as que o curso usa:
  python3 tools/foto.py met 254872 vinho-anfora
      — The Met, só objetos com domínio público (CC0);
  python3 tools/foto.py commons "Colosseo 2020.jpg" coliseu
      — Wikimedia Commons, só licenças CC0, CC BY e CC BY-SA, com o autor.

  python3 tools/foto.py met-busca "donkey" [grego]
      — lista candidatos do Met (domínio público, com foto); `grego` limita ao departamento de
        arte grega e romana. Não baixa nada;
  python3 tools/foto.py met-folha "donkey" "wine jar" ...
      — monta uma folha de contato (scratchpad/folha.png) com os 8 primeiros candidatos de cada
        busca, numerados, para escolher a imagem de cada palavra de uma vez.

A imagem é reduzida a 960 px de largura (JPEG). A saída é o JSON da entrada; `alt` e
`expl` ficam vazios de propósito, para o `validate.py` reprovar até alguém escrever o que
a foto mostra e por que ela está ali. O crédito já vem preenchido.

  python3 tools/foto.py commons-busca "campfire" "fishing rod" ...
      — só lista (título, licença, autor), sem baixar miniaturas: é o que passa quando a Wikimedia
        está limitando os downloads. Escolhido o arquivo, use `commons "<título>" <chave>`.
  python3 tools/foto.py commons-folha "campfire" "fishing rod" ...
      — como met-folha, mas na Wikimedia Commons (só licenças aceitas); imprime título, licença e autor
        de cada miniatura. Escolhido o arquivo, use `commons "<título>" <chave>`.

  python3 tools/foto.py capa cupola terracota
      — prepara uma foto de `media.photos` para abrir um texto (`cover`): grava nela o tom da
        página (terracota, lima, azul, ouro, mar, rosa) e a luz de fundo (`amb`, 24 px).

Wikimedia limita pedidos seguidos (HTTP 429, retry-after de poucos segundos): o script espera 5 s
entre pedidos à Wikimedia e, se mesmo assim cair em 429, espera e repete.
"""
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "media"
UA = {"User-Agent": "DailyLanguageLearning/1.0 (estudo pessoal)"}
LICENCAS = ("CC0", "CC BY", "CC BY-SA", "Public domain", "PD")


_ULTIMO = [0.0]


def get(url: str, bruto: bool = False, tentativas: int = 4):
    wiki = "wiki" in url
    if wiki:                                         # o IP de saída é compartilhado: ~1 em 4 pedidos passa
        tentativas = max(tentativas, 14)
    for i in range(tentativas):
        if wiki:
            time.sleep(max(0.0, 4.0 - (time.time() - _ULTIMO[0])))
            _ULTIMO[0] = time.time()
        try:
            dado = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            return dado if bruto else json.loads(dado)
        except Exception as e:                       # 429 e quedas de rede: espera e repete
            print(f"  nova tentativa ({str(e)[:50]})", file=sys.stderr)
            time.sleep(1 if wiki else 15 * (i + 1))
    raise SystemExit("não consegui baixar: " + url)


def salvar(dado: bytes, chave: str) -> str:
    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{chave}.jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "-", "-vf", "scale='min(960,iw)':-2",
                    "-q:v", "4", str(destino)], input=dado, check=True)
    return destino.name


def met(oid: str, chave: str) -> dict:
    o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
    if not o.get("isPublicDomain"):
        raise SystemExit("objeto sem domínio público: não entra")
    url = o.get("primaryImage") or o.get("primaryImageSmall")
    arq = salvar(get(url, bruto=True), chave)
    return {"file": arq, "alt": "", "expl": "",
            "cred": f"{o['title']}, {o['objectDate']}. The Metropolitan Museum of Art, domínio público.",
            "page": o["objectURL"]}


def commons(titulo: str, chave: str) -> dict:
    nome = "File:" + titulo.removeprefix("File:")
    q = ("https://en.wikipedia.org/w/api.php?action=query&format=json&prop=imageinfo"
         "&iiprop=extmetadata|url&iiurlwidth=960&titles=" + urllib.parse.quote(nome))
    pag = next(iter(get(q)["query"]["pages"].values()))
    ii = pag["imageinfo"][0]
    m = ii["extmetadata"]
    lic = m["LicenseShortName"]["value"]
    if not any(lic.startswith(l) for l in LICENCAS):
        raise SystemExit(f"licença {lic!r} não é aceita")
    autor = re.sub(r"<[^>]+>", "", m["Artist"]["value"]).strip()
    url = ii["thumburl"].split("?")[0].replace("thumb.wikimedia.org", "upload.wikimedia.org")
    arq = salvar(get(url, bruto=True), chave)
    return {"file": arq, "alt": "", "expl": "", "cred": f"Foto: {autor}, {lic}, via Wikimedia Commons.",
            "page": "https://commons.wikimedia.org/wiki/" + nome.replace(" ", "_")}


def met_busca(termos: str, grego: bool = False, n: int = 8):
    """Candidatos do Met (API v1.1): [(id, título, data, departamento, url_miniatura)]."""
    q = urllib.parse.quote(termos)
    dep = "&departmentId=13" if grego else ""
    r = get(f"https://collectionapi.metmuseum.org/public/collection/v1.1/search?q={q}"
            f"&hasImages=true&isPublicDomain=true{dep}&limit={n}&offset=0")
    out = []
    for oid in (r.get("objectIDs") or [])[:n]:
        try:
            o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}", tentativas=1)
        except SystemExit:                      # objeto retirado do acervo (404): pula
            continue
        out.append((oid, o.get("title", ""), o.get("objectDate", ""), o.get("department", ""),
                    o.get("primaryImageSmall") or o.get("primaryImage")))
    return out


def met_folha(buscas: list, destino: pathlib.Path):
    """Uma linha por busca, até 8 miniaturas numeradas; imprime os ids de cada coluna."""
    from PIL import Image, ImageDraw
    L, A = 150, 150
    folha = Image.new("RGB", (L * 8, (A + 14) * len(buscas)), "white")
    d = ImageDraw.Draw(folha)
    for li, b in enumerate(buscas):
        grego = b.startswith("grego:")
        termos = b.removeprefix("grego:")
        cands = met_busca(termos, grego)
        print(f"[{li}] {b}")
        for ci, (oid, tit, dt_, dep, url) in enumerate(cands):
            print(f"   {ci}: {oid} | {tit[:60]} | {dt_} | {dep}")
            if not url:
                continue
            im = Image.open(__import__("io").BytesIO(get(url, bruto=True))).convert("RGB")
            im.thumbnail((L, A))
            folha.paste(im, (ci * L, li * (A + 14) + 14))
            d.text((ci * L + 3, li * (A + 14) + 1), f"{li}.{ci}", fill="black")
    folha.save(destino)
    print("folha:", destino)


def commons_busca(termos: str, n: int = 6):
    """Candidatos da Commons com licença aceita: [(título, licença, autor, url_miniatura)]."""
    q = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search"
         "&gsrnamespace=6&gsrlimit=%d&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=250&gsrsearch=%s"
         % (n * 2, urllib.parse.quote(termos + " filetype:bitmap")))
    pags = (get(q).get("query") or {}).get("pages", {}).values()
    out = []
    for p in sorted(pags, key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata") or {}
        lic = (m.get("LicenseShortName") or {}).get("value", "")
        if not any(lic.startswith(l) for l in LICENCAS):
            continue
        autor = re.sub(r"<[^>]+>", "", (m.get("Artist") or {}).get("value", "")).strip()
        turl = (ii.get("thumburl") or "").split("?")[0].replace("thumb.wikimedia.org", "upload.wikimedia.org")
        out.append((p["title"].removeprefix("File:"), lic, autor[:40], turl))
    return out[:n]


def commons_folha(buscas: list, destino: pathlib.Path):
    from PIL import Image, ImageDraw
    import io
    L, A = 150, 150
    folha = Image.new("RGB", (L * 6, (A + 14) * len(buscas)), "white")
    d = ImageDraw.Draw(folha)
    for li, b in enumerate(buscas):
        print(f"[{li}] {b}", flush=True)
        for ci, (tit, lic, autor, url) in enumerate(commons_busca(b)):
            print(f"   {ci}: {tit} | {lic} | {autor}", flush=True)
            if not url:
                continue
            try:
                im = Image.open(io.BytesIO(get(url, bruto=True))).convert("RGB")
            except Exception:
                continue
            im.thumbnail((L, A))
            folha.paste(im, (ci * L, li * (A + 14) + 14))
            d.text((ci * L + 3, li * (A + 14) + 1), f"{li}.{ci}", fill="black")
    folha.save(destino)
    print("folha:", destino)


TONS = ("terracota", "lima", "azul", "ouro", "mar", "rosa")


def capa(chave: str, tom: str) -> None:
    """Grava `tone` e `amb` na foto; a página tira daí a cor de destaque e a luz de fundo."""
    import base64
    if tom not in TONS:
        raise SystemExit("tom desconhecido; use " + ", ".join(TONS))
    arq = ROOT / "state" / "week.json"
    w = json.loads(arq.read_text(encoding="utf-8"))
    f = w["media"]["photos"][chave]
    mini = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / f["file"]), "-vf",
                           "scale=24:-2,sidedata=mode=delete", "-q:v", "6", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout
    f["tone"], f["amb"] = tom, "data:image/jpeg;base64," + base64.b64encode(mini).decode()
    arq.write_text(json.dumps(w, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(chave, tom, len(f["amb"]), "caracteres")


def main() -> int:
    if len(sys.argv) == 4 and sys.argv[1] == "capa":
        capa(sys.argv[2], sys.argv[3])
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "commons-busca":
        for b in sys.argv[2:]:
            print(f"[{b}]", flush=True)
            for ci, (tit, lic, autor, _) in enumerate(commons_busca(b, 8)):
                print(f"   {ci}: {tit} | {lic} | {autor}", flush=True)
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "commons-folha":
        commons_folha(sys.argv[2:], pathlib.Path(__import__("os").environ.get("FOLHA", "folha.png")))
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "met-busca":
        for c in met_busca(sys.argv[2], len(sys.argv) > 3 and sys.argv[3] == "grego"):
            print(" | ".join(str(x) for x in c[:4]))
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "met-folha":
        met_folha(sys.argv[2:], pathlib.Path(__import__("os").environ.get("FOLHA", "folha.png")))
        return 0
    if len(sys.argv) != 4 or sys.argv[1] not in ("met", "commons"):
        print(__doc__)
        return 2
    _, fonte, ref, chave = sys.argv
    r = met(ref, chave) if fonte == "met" else commons(ref, chave)
    print(json.dumps({chave: r}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
