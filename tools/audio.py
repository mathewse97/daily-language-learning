#!/usr/bin/env python3
"""Gera o áudio da semana (voz sintética, Kokoro) e grava os tempos em state/week.json.

Roda no domingo, depois de o grego, o italiano e o inglês estarem escritos e antes do
`validate.py`. Não roda no GitHub Actions: precisa dos modelos, que não moram no repositório.

O que gera, em docs/audio/ (os arquivos de semanas antigas são apagados):
  · uma faixa com as frases gregas, mais um clipe por palavra;
  · uma faixa por texto de italiano e de inglês;
  · em state/week.json: `audio.greek`, e `audio` em cada cartão de italiano e inglês
    que tem texto (formas em WEEK_PACKET_SCHEMA.md).

Vozes: grego — a voz `em_alex` lendo fonemas do ático restaurado; italiano — `im_nicola`;
inglês — `am_michael`. Em diálogo (cada fala abre com `Nome:`) só há vozes masculinas, diferentes entre
si (decisão de Mathews, 24/11/2026): o 1º falante usa a voz acima e o 2º, `am_adam` (inglês) ou uma mistura
de `im_nicola` e `em_santa` (italiano, que só tem uma voz masculina); o rótulo aparece na página e não é falado. O grego é a reconstrução acadêmica aproximada que o espeak-ng
oferece (voz `grc`) com as correções do curso (aspiradas, ζ = zd, ditongos longos com iota):
voz sintética de uma língua que ninguém ouviu, não áudio atestado. A página diz isso.

Preparação, uma vez:
  pip install kokoro-onnx==0.6.1 espeakng-loader numpy onnx      (e ffmpeg no PATH)
  kokoro-v1.0.onnx e voices-v1.0.bin, das releases de
  github.com/thewh1teagle/kokoro-onnx, numa pasta qualquer. Na primeira vez o script grava ao lado
  uma cópia do modelo que também informa a duração dos fonemas (ver `com_duracoes`).

Cada frase é sintetizada uma vez só (desde 24/12/2026; antes, uma vez por palavra): a semana sai em
cerca de dois minutos, e o destaque acompanha a palavra no instante em que ela é dita.
Italiano e inglês (versão escolhida por Mathews, de ouvido, em 24/12/2026): modelo completo, sem o
silêncio que o modelo deixa nas pontas de cada frase, pausas curtas de conversa e 64 kbps.

Uso:  python3 tools/audio.py --modelos PASTA [--libs PASTA_COM_OS_PACOTES]
"""
import argparse
import ctypes
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEEK = ROOT / "state" / "week.json"
OUT = ROOT / "docs" / "audio"
SR = 24000
FIM = re.compile(r"[.?!][»”\"]?$")


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--modelos", required=True, help="pasta com os .onnx e voices-v1.0.bin")
    p.add_argument("--libs", help="pasta com pacotes Python a acrescentar ao sys.path")
    return p.parse_args()


def mp3(np, samples, dest, kbps=24):
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", "-af", "loudnorm=I=-18", "-ar", str(SR), "-b:a", f"{kbps}k", str(dest)],
                   input=pcm, check=True)


# ---------------------------------------------------------------- grego: fonemas
def fonemas_gregos():
    import espeakng_loader as L
    e = ctypes.CDLL(L.get_library_path())
    e.espeak_Initialize(0x0002, 0, L.get_data_path().encode(), 0)
    e.espeak_SetVoiceByName(b"grc")
    e.espeak_TextToPhonemes.restype = ctypes.c_char_p

    def fon(txt):
        b = ctypes.c_char_p(txt.encode("utf-8"))
        ptr = ctypes.pointer(b)
        out = []
        while ptr.contents.value:
            r = e.espeak_TextToPhonemes(ptr, 1, 2)
            if not r:
                break
            out.append(r.decode())
        return " ".join(out)

    def atico(ipa):
        ipa = ipa.replace("_", "")
        ipa = ipa.replace("ɛɪː", "ɛːi").replace("aɪː", "aːi").replace("ɔɪː", "ɔːi")
        ipa = ipa.replace("ɪ", "i").replace("ʊ", "u")
        ipa = ipa.replace("f", "pʰ").replace("θ", "tʰ").replace("x", "kʰ")
        ipa = re.sub(r"z(?!d)", "zd", ipa)
        return re.sub(r"\s+", " ", ipa).strip()
    return lambda txt: atico(fon(txt))


# ---------------------------------------------------------------- modelo com durações
def com_duracoes(pasta, nome):
    """Devolve o caminho do modelo com a saída `duration` (criado uma vez, ao lado do original).

    O Kokoro calcula por dentro quantos quadros cada fonema dura, mas o arquivo publicado não
    mostra esse número. Aqui ele só ganha uma saída a mais; nada no som muda. É isso que dá o
    início exato de cada palavra com uma única síntese por frase.
    """
    novo = pasta / nome.replace(".onnx", ".dur.onnx")
    if novo.exists():
        return novo
    import onnx
    m = onnx.load(str(pasta / nome))
    redondos = {n.output[0] for n in m.graph.node if n.op_type == "Round"}
    alvo = next(n.output[0] for n in m.graph.node if n.op_type in ("Clip", "Max") and n.input[0] in redondos)
    m.graph.node.append(onnx.helper.make_node("Identity", [alvo], ["duration"], name="dur_out"))
    m.graph.output.append(onnx.helper.make_tensor_value_info("duration", onnx.TensorProto.FLOAT, None))
    onnx.save(m, str(novo))
    return novo


def distancia(a, b):
    """Distância de edição entre duas cadeias de fonemas."""
    lin = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        ant, lin[0] = lin[0], i
        for j, y in enumerate(b, 1):
            ant, lin[j] = lin[j], min(lin[j] + 1, lin[j - 1] + 1, ant + (x != y))
    return lin[-1]


def inicios(frase, soltas):
    """Em que posição de `frase` (fonemas da frase inteira) começa cada palavra.

    Falada em sequência, uma palavra se cola à outra ("for the" vira um bloco só) ou se abre em
    duas ("$35"). Por isso o corte não pode seguir os espaços: escolhe-se, entre todos, o que
    deixa cada trecho mais parecido com a palavra dita sozinha, de preferência num espaço.
    """
    melhor = {0: (0.0, [])}
    for k, p in enumerate(soltas):
        prox, p = {}, p.replace(" ", "")
        resta = len(soltas) - k - 1
        for de, (custo, cortes) in melhor.items():
            fins = [len(frase)] if not resta else range(de + 1, min(len(frase) - resta, de + len(p) + 7) + 1)
            for ate in fins:
                c = custo + distancia(p, frase[de:ate].replace(" ", ""))
                c += 0 if ate == len(frase) or frase[ate - 1] == " " else .4
                if ate not in prox or c < prox[ate][0]:
                    prox[ate] = (c, cortes + [de])
        melhor = prox
    return melhor[len(frase)][1]


# ---------------------------------------------------------------- síntese
def main() -> int:
    a = args()
    if a.libs:
        sys.path.insert(0, a.libs)
    import numpy as np
    from kokoro_onnx import Kokoro
    mod = pathlib.Path(a.modelos)
    abre = lambda n: Kokoro(str(com_duracoes(mod, n)), str(mod / "voices-v1.0.bin"))
    cheio = abre("kokoro-v1.0.onnx")
    sil = lambda s: np.zeros(int(SR * s), dtype=np.float32)

    def frase(model, voz, vel, lang, itens, fon=False):
        """itens = [(exibido, falado|None)]; devolve (amostras, início de cada item em s).
        `voz` é o nome de uma voz ou ('mistura', a, b, peso): estilo = peso·a + (1−peso)·b."""
        if isinstance(voz, tuple):
            _, va, vb, w_ = voz
            estilo = w_ * model.get_voice_style(va) + (1 - w_) * model.get_voice_style(vb)
        else:
            estilo = model.get_voice_style(voz)
        tk = model.tokenizer
        sp = [s for _, s in itens if s]
        if not sp:
            return sil(0), [0.0] * len(itens)
        fala = lambda x: "".join(tk.known(x if fon else tk.phonemize(x, lang))).strip()
        ph = fala(" ".join(sp))
        pos = inicios(ph, [fala(s) for s in sp])
        ids = tk.tokenize(ph)
        assert len(ids) == len(ph), "um fonema por símbolo"
        x, d = model._infer(ids, model._style_for(estilo, len(ids)), vel)
        c = np.concatenate([[0], np.cumsum(d)]) * 600 / SR          # 600 amostras por quadro
        assert abs(c[-1] - len(x) / SR) < .05, "durações não batem com o áudio"
        ini, j = [], 0
        for _, s in itens:
            ini.append(float(c[pos[j] + 1]) if s else None)         # +1: o símbolo de início
            j += bool(s)
        prox = float(c[-1])
        for i in range(len(ini) - 1, -1, -1):                       # o que não é falado começa junto com o seguinte
            ini[i] = prox = prox if ini[i] is None else ini[i]
        return x, ini

    def apara(x, ini):
        """Tira o silêncio das pontas da frase e desconta dos tempos o que saiu do começo."""
        som = np.nonzero(np.abs(x) > .012)[0]
        de, ate = max(0, som[0] - int(.03 * SR)), min(len(x), som[-1] + int(.06 * SR))
        return x[de:ate], [min(max(0.0, t - de / SR), (ate - de) / SR) for t in ini]

    def partes(tokens):
        out, cur = [], []
        for t in tokens:
            cur.append(t)
            if FIM.search(t[0]):
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        return out

    def faixa(model, voz, vel, lang, paragrafos, nome):
        """`voz` é uma voz só ou uma lista com uma voz por parágrafo (diálogos)."""
        amostras, tempos, t = [], [], 0.0
        for pi, par in enumerate(paragrafos):
            ps = partes(par)
            vz = voz[pi] if isinstance(voz, list) else voz
            for si, s in enumerate(ps):
                if not any(f for _, f in s):          # só o rótulo de quem fala: nada a dizer
                    tempos += [round(t, 2)] * len(s)
                    continue
                x, ini = apara(*frase(model, vz, vel, lang, s))
                amostras.append(x)
                tempos += [round(t + v, 2) for v in ini]
                t += len(x) / SR
                g = 0.5 if si == len(ps) - 1 else 0.28
                amostras.append(sil(g))
                t += g
        mp3(np, np.concatenate(amostras), OUT / nome, 64)
        return tempos

    week = json.loads(WEEK.read_text(encoding="utf-8"))
    n = week["week"]
    pre = f"w{n:02d}_"
    OUT.mkdir(parents=True, exist_ok=True)
    limpa = lambda w: re.sub(r"[.,·;:]", "", w)

    # ---- grego: uma faixa com as frases; cada frase é um trecho
    fon = fonemas_gregos()
    amostras, sents, tempos, t = [], [], [], 0.0
    for i, fr in enumerate(week["greek"]["sentences"]):
        pal = fon(" ".join(limpa(w[1]) for w in fr)).split()
        assert len(pal) == len(fr), f"frase {i + 1}: {len(pal)} fonemas para {len(fr)} palavras"
        x, ini = frase(cheio, "em_alex", 0.82, "es", [(w[1], p) for w, p in zip(fr, pal)], fon=True)
        amostras += [x, sil(0.7)]
        tempos.append([round(t + v, 2) for v in ini])
        sents.append([round(t, 2), round(t + len(x) / SR, 2)])
        t += len(x) / SR + 0.7
    mp3(np, np.concatenate(amostras), OUT / f"{pre}grc.mp3")
    palavras = {}
    for j, w in enumerate(dict.fromkeys(limpa(w[1]) for fr in week["greek"]["sentences"] for w in fr)):
        x, _ = cheio.create(fon(w), voice="em_alex", speed=0.78, lang="es", is_phonemes=True)
        arq = f"{pre}grc_{j:02d}.mp3"
        mp3(np, x, OUT / arq)
        palavras[w] = arq
    week.setdefault("audio", {})["greek"] = {"file": f"{pre}grc.mp3", "sent": sents, "t": tempos, "words": palavras}
    print(f"grego · {round(t, 1)} s · {len(palavras)} palavras", flush=True)

    # ---- italiano e inglês
    def tok_it(txt):
        toks, out = txt.split(), []
        for i, tk in enumerate(toks):
            if re.fullmatch(r"\d+", tk) and i + 1 < len(toks) and toks[i + 1].startswith("("):
                out.append((tk, None))      # o algarismo não é falado; o extenso entre parênteses é
                continue
            out.append((tk, re.sub(r"[()«»“”\"]", "", tk) or None))
        return out

    ROTULO = re.compile(r"^[A-ZÀ-Ý][\w'À-ÿ]*:$")

    def dialogo(toks, vozes):
        """Divide os tokens em um parágrafo por fala (rótulo `Nome:` abre a fala). O rótulo aparece e não é
        falado; cada falante, na ordem em que surge, ganha uma voz de `vozes`. Sem rótulo: uma voz só."""
        if not toks or not ROTULO.match(toks[0][0]):      # só é diálogo se o texto abre com um rótulo
            return [toks], vozes[0]
        pars, vz, falantes = [], [], []
        for tk, sp in toks:
            if ROTULO.match(tk):
                if tk not in falantes:
                    falantes.append(tk)
                pars.append([(tk, None)]); vz.append(vozes[(falantes.index(tk)) % len(vozes)])
            else:
                pars[-1].append((tk, sp))
        return pars, vz

    for d in week["days"]:
        for c in d["cards"]:
            if c["lang"] == "it" and c.get("text") and d["d"] != 0:
                arq = f"{pre}it{d['d']}.mp3"
                pars, vz = dialogo(tok_it(c["text"]), ["im_nicola", ("mistura", "im_nicola", "em_santa", 0.6)])
                tempos = faixa(cheio, vz, 0.95, "it", pars, arq)
                c["audio"] = {"file": arq, "t": tempos}
                print("italiano", d["d"], len(tempos), "palavras", flush=True)
            if c["lang"] == "en" and c.get("body") and c.get("title"):
                arq = f"{pre}en{d['d']}.mp3"
                toks = [(tk, re.sub(r"[“”\"]", "", tk) or None) for p in c["body"] for tk in p.split()]
                rotulados = sum(1 for p in c["body"] if p.split() and ROTULO.match(p.split()[0]))
                if rotulados >= max(2, len(c["body"]) // 2):          # diálogo: a maioria das falas abre com `Nome:`; um "Subject:" solto não conta
                    pars, vz = [], []
                    falantes = []
                    for p in c["body"]:
                        tk0 = p.split()[0]
                        if tk0 not in falantes:
                            falantes.append(tk0)
                        pars.append([(tk, None if i == 0 else re.sub(r"[“”\"]", "", tk) or None) for i, tk in enumerate(p.split())])
                        vz.append(["am_michael", "am_adam"][falantes.index(tk0) % 2])
                else:
                    pars = [[(tk, re.sub(r"[“”\"]", "", tk) or None) for tk in p.split()] for p in c["body"]]
                    vz = "am_michael"
                tempos = faixa(cheio, vz, 0.97, "en-us", pars, arq)
                c["audio"] = {"file": arq, "t": tempos}
                print("inglês", d["d"], len(tempos), "palavras", flush=True)

    WEEK.write_text(json.dumps(week, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in OUT.glob("*.mp3"):
        if not f.name.startswith(pre):
            f.unlink()
    print("pronto: confira com validate.py e build.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
