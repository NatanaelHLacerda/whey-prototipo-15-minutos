#!/usr/bin/env python3
"""Confere os modelos pedidos em itens.json. Uso: python producao/3d/conferir.py [nome ...]

Só precisa de Python 3.8. Sai com erro se um modelo entregue tiver problema; faltar item não é erro.
"""
import json
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
FOLGA = 0.15  # quanto a medida pode variar
MATERIAIS = {"faz_fosco", "faz_metal", "faz_luz_ffe08a"}


def ler(caminho):
    b = caminho.read_bytes()
    if b[:4] != b"glTF":
        raise ValueError("não é um .glb")
    return json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])


def conferir(item, g):
    """Lista de problemas do modelo, e o total de triângulos."""
    ruim, total = [], 0
    menor, maior = [1e9] * 3, [-1e9] * 3
    nos = g.get("nodes", [])
    malhas = {n.get("name", "?"): n for n in nos if "mesh" in n}
    faltam = [p for p in item["partes"] if p not in malhas]
    sobram = [p for p in malhas if p not in item["partes"]]
    if faltam:
        ruim.append("faltam as partes: " + ", ".join(faltam))
    if sobram:
        ruim.append("partes que não foram pedidas: " + ", ".join(sobram))
    if g.get("images"):
        ruim.append("tem imagem: a cor deve ficar nos vértices")
    if g.get("animations") or g.get("skins"):
        ruim.append("tem animação ou esqueleto")
    nomes = {m.get("name", "?") for m in g.get("materials", [])}
    if not nomes or nomes - MATERIAIS:
        ruim.append("material fora do padrão: " + (", ".join(sorted(nomes - MATERIAIS)) or "nenhum material"))
    if any(n.get("children") for n in nos):
        ruim.append("há partes dentro de partes: deixe todas soltas, no mesmo nível")
    for nome, n in malhas.items():
        giro, escala = n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1])
        if "matrix" in n or abs(abs(giro[3]) - 1) > 1e-3 or any(abs(e - 1) > 1e-3 for e in escala):
            ruim.append("aplique rotação e escala em " + nome)
        lugar = n.get("translation", [0, 0, 0])
        for q in g["meshes"][n["mesh"]]["primitives"]:
            pos = g["accessors"][q["attributes"]["POSITION"]]
            total += (g["accessors"][q["indices"]]["count"] if "indices" in q else pos["count"]) // 3
            if "COLOR_0" not in q["attributes"]:
                ruim.append("sem cor nos vértices em " + nome)
            if nome not in item.get("fora_da_medida", []):
                menor = [min(a, b + c) for a, b, c in zip(menor, pos["min"], lugar)]
                maior = [max(a, b + c) for a, b, c in zip(maior, pos["max"], lugar)]
    if total > item["max_triangulos"]:
        ruim.append("%d triângulos, o máximo é %d" % (total, item["max_triangulos"]))
    if maior[0] > menor[0]:
        for eixo, a, b, quer in zip(("largura", "altura", "fundo"), menor, maior, item["medida_m"]):
            if abs(b - a - quer) > max(quer * FOLGA, 0.03):
                ruim.append("%s de %.2f m, o pedido é %.2f" % (eixo, b - a, quer))
        if item.get("base_no_chao", True) and abs(menor[1]) > 0.06:
            ruim.append("a base está em y %.2f, e devia estar em 0" % menor[1])
    return ruim, total


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pedido = json.loads((AQUI / "itens.json").read_text(encoding="utf-8"))
    pasta, so = RAIZ / pedido["pasta"], set(sys.argv[1:])
    estranhos = so - {i["nome"] for i in pedido["itens"]}
    if estranhos:
        sys.exit("não está no pedido: " + ", ".join(sorted(estranhos)))
    prontos = falhas = 0
    for lote, texto in pedido["lotes"].items():
        print("\nLOTE %s. %s" % (lote, texto))
        for item in (i for i in pedido["itens"] if str(i["lote"]) == lote and (not so or i["nome"] in so)):
            arquivo = pasta / (item["nome"] + ".glb")
            if not arquivo.exists():
                print("  falta   " + item["nome"])
                continue
            try:
                ruim, total = conferir(item, ler(arquivo))
            except (ValueError, KeyError, IndexError, struct.error) as e:
                ruim, total = ["não consegui ler: %r" % e], 0
            prontos += not ruim
            falhas += bool(ruim)
            print("  %s %s (%d triângulos)" % ("AJUSTE " if ruim else "ok     ", item["nome"], total))
            for r in ruim:
                print("            - " + r)
    print("\n%d prontos, %d para ajustar, de %d pedidos" % (prontos, falhas, len(pedido["itens"])))
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
