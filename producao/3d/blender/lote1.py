"""Lote 1: as formas simples do começo do jogo, agora como modelos.
Uso: blender -b --factory-startup -t 4 -P producao/3d/blender/lote1.py -- [nome ...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from base import *


def disco(r, cor=LEITE, n=14):
    p = Peca()
    p.torno([(r, -0.006, cor), (r, 0.006, cor)], n=n)
    return p


def balde():
    p = Peca()
    parede = lambda y: 0.134 + y * 0.147
    p.torno([(0.13, 0.0, ACO), (0.142, 0.0, ACO), (0.146, 0.03, ZINCO), (parede(0.1) + 0.008, 0.1, CINZA), (parede(0.1) + 0.014, 0.112, CINZA), (parede(0.12) + 0.008, 0.124, ZINCO),
             (parede(0.21) + 0.008, 0.21, CINZA), (parede(0.21) + 0.014, 0.222, CINZA), (parede(0.23) + 0.008, 0.234, ZINCO),
             (parede(0.29) + 0.008, 0.29, CLARO), (0.19, 0.3, CLARO), (0.186, 0.31, CLARO), (parede(0.29), 0.298, CINZA), (parede(0.0), 0.012, CINZA2)], n=14, mat=METAL)
    for s in (1, -1):      # orelhas de ferro com rebite, onde a alça prende
        p.prisma([(-0.028, -0.035), (0.028, -0.035), (0.02, 0.03), (-0.02, 0.03)], 0.012, ACO, s * 0.187, 0.268, 0, (0, 90, 0))
        p.cl(0.009, 0.014, CLARO, s * 0.196, 0.262, 0, (0, 0, 90), n=6)
    alca = lambda a: (math.cos(a) * 0.186, 0.27 + math.sin(a) * 0.206, -math.sin(a) * 0.03)
    p.tubo([alca(i / 12 * math.pi) for i in range(13)], 0.008, ACO, n=5)
    p.tubo([alca(math.pi * k) for k in (0.38, 0.46, 0.54, 0.62)], 0.019, MAD, n=6)      # pegada de madeira
    return {"corpo": p, "leite": (disco(0.158), (0, 0.03, 0))}


def latao(p, x, y, z, e=1.0, n=12, faixa=VAGUA):
    """Latão de leite, sem a tampa. O gargalo termina em y + 0,52."""
    p.torno([(0.15, 0, CINZA), (0.166, 0.025, ZINCO), (0.166, 0.13, faixa), (0.166, 0.2, ZINCO), (0.166, 0.36, CINZA), (0.172, 0.37, CINZA), (0.166, 0.385, CLARO),
             (0.105, 0.465, ZINCO), (0.1, 0.505, CINZA), (0.122, 0.515, CINZA), (0.118, 0.525, CINZA)], x, y, z, n=n, mat=METAL, e=e)
    for s in (1, -1):
        p.tubo([(x + s * a * e, y + b * e, z) for a, b in ((0.125, 0.44), (0.17, 0.455), (0.182, 0.41), (0.162, 0.35))], 0.012 * e, CINZA2, n=4)


def tampa(e=1.0, n=12):
    p = Peca()
    p.torno([(0.095, -0.02, CINZA), (0.128, -0.02, CINZA), (0.128, 0.004, CINZA), (0.1, 0.018, CINZA2), (0.03, 0.022, CINZA2), (0.03, 0.036, CINZA2)], n=n, mat=METAL, e=e)
    return p


def carrinho():
    p = Peca()
    for i in range(5):      # assoalho de ripas
        p.cx((0.142, 0.03, 1.13), MAD, -0.296 + i * 0.148, 0.435, 0.0, (0, rr(-0.5, 0.5), 0), v=0.09)
    for z in (-0.42, 0.42):
        p.cx((0.7, 0.05, 0.07), MAD2, 0, 0.395, z)
    for s in (1, -1):
        x = s * 0.365
        p.cx((0.03, 0.09, 1.15), VAGUA, x, 0.5, 0, v=0.03)      # tábua pintada em cima da crua
        p.cx((0.028, 0.075, 1.13), MAD, x, 0.592, 0, (0.6 * s, 0, 0), v=0.05)
        for z in (-0.5, 0.48):
            p.cx((0.035, 0.27, 0.05), MAD2, s * 0.373, 0.52, z)
        p.cano((s * 0.3, 0.4, -0.6), (s * 0.31, 0.4, 0.5), 0.024, MAD2, n=5)      # varal inteiro: roda, assoalho e cabo
        p.cano((s * 0.31, 0.4, 0.5), (s * 0.33, 0.85, 1.05), 0.023, MAD2, n=6)
        p.cano((s * 0.329, 0.83, 1.02), (s * 0.336, 0.862, 1.15), 0.03, COURO, n=6)
        p.cx((0.045, 0.4, 0.05), MAD2, s * 0.32, 0.2, 0.46, (-4, 0, 0))
        p.cx((0.09, 0.03, 0.12), ACO, s * 0.32, 0.015, 0.475)
        p.cx((0.03, 0.27, 0.05), ACO, s * 0.09, 0.32, -0.6, (0, 0, 0))
    p.cx((0.64, 0.05, 0.05), MAD2, 0, 0.44, -0.6)
    p.cano((-0.32, 0.2, 0.46), (0.32, 0.2, 0.46), 0.016, MAD2, n=5)
    p.cx((0.72, 0.1, 0.03), OXI, 0, 0.51, -0.572, v=0.03)
    lat = {}
    for i, z in enumerate((-0.38, -0.01, 0.36)):
        latao(p, 0, 0.45, z, n=10)
        lat["tampa_%d" % i] = (tampa(n=10), (0, 0.985, z))
    r = Peca()      # roda de madeira com aro de ferro
    r.torno([(0.23, -0.032, CINZA2), (0.23, 0.032, CINZA2), (0.205, 0.032, MAD), (0.178, 0.026, MAD), (0.178, -0.026, MAD), (0.205, -0.032, CINZA2)], r=(0, 0, 90), n=12, fecha=True)
    for i in range(3):
        r.cx((0.03, 0.37, 0.04), MAD, 0, 0, 0, (i * 60 + 10, 0, 0), v=0.06)
    r.cl(0.05, 0.12, OXI, 0, 0, 0, (0, 0, 90), n=8)
    r.cl(0.018, 0.23, ACO, 0, 0, 0, (0, 0, 90), n=6)
    return {"corpo": p, "roda": (r, (0, 0.23, -0.62)), **lat}


def caixote():
    p = Peca()
    for i in range(5):
        p.cx((0.7, 0.018, 0.09), MAD, 0, 0.031, -0.19 + i * 0.095, (0, rr(-0.4, 0.4), 0), v=0.1)
    for x in (-0.24, 0.24):
        p.cx((0.06, 0.022, 0.47), MAD2, x, 0.011, 0)
    for s in (1, -1):
        for y, h, c in ((0.062, 0.076, MAD), (0.131, 0.05, "9a6b42")):      # duas ripas de cada lado, com vão
            p.cx((0.74, h, 0.018), c, 0, y + rr(-0.002, 0.002), s * 0.241, (0, 0, rr(-0.3, 0.3)), v=0.06)
            p.cx((0.018, h, 0.464), c, s * 0.356, y, 0, v=0.06)
        for t in (1, -1):
            p.cx((0.036, 0.13, 0.036), MAD2, s * 0.329, 0.1, t * 0.214)
            for y in (0.062, 0.131):
                p.cl(0.007, 0.006, CINZA2, s * 0.33, y, t * 0.251, (90, 0, 0), n=4)
        p.tubo([(s * 0.366, 0.128, -0.075), (s * 0.378, 0.1, -0.04), (s * 0.38, 0.093, 0), (s * 0.378, 0.1, 0.04), (s * 0.366, 0.128, 0.075)], 0.009, CREME, n=4)      # alça de corda
    return {"corpo": p}


ITENS = {f.__name__: f for f in (balde, carrinho, caixote)}
if __name__ == "__main__":
    pedidos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for i, (nome, f) in enumerate(ITENS.items()):
        if not pedidos or nome in pedidos:
            rnd.seed(7 + i)
            grava(nome, f())
