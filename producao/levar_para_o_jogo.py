#!/usr/bin/env python3
"""Leva a pasta prototipo/ deste repositório para dentro do jogo, ensinando cada passo.

  python producao/levar_para_o_jogo.py CAMINHO_DO_JOGO                  só mostra, não muda nada
  python producao/levar_para_o_jogo.py CAMINHO_DO_JOGO --aplicar        cria um ramo e junta as mudanças
  ... --aplicar --godot CAMINHO_DO_GODOT                                e também roda os testes

Junta em três vias: a versão que o jogo recebeu da última vez, a versão nova daqui e o que o jogo
adaptou. Assim as adaptações do jogo continuam. Nunca faz commit, nunca envia e nunca muda a versão.
Só precisa de Python 3.9 e git.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
PASTA = "prototipo"
ORIGEM = PASTA + "/ORIGEM.txt"
PRIMEIRO = "636e025"  # o commit que entrou no jogo na versão 0.34.0, antes de existir o ORIGEM.txt

# O que o jogo adaptou e não pode se perder: arquivo, texto, deve existir?, por quê
ADAPTACOES = [
    ("jogo.gd", "Partida.hora_do_teste", True, "o dia do protótipo é só dele"),
    ("jogo.gd", "Rede.fechar_prototipo()", True, "sair volta para a fazenda"),
    ("jogo.gd", "Rede.relogio =", False, "o relógio do jogo é o do servidor: o protótipo não pode trocar"),
    ("telas.gd", "jogo.sair", True, "o botão de sair chama a volta para a fazenda"),
    ("telas.gd", "get_tree().quit()", False, "sair do protótipo não pode fechar o jogo"),
]


def git(onde, *args, erro=True):
    r = subprocess.run(["git", "-C", str(onde), *args], capture_output=True)
    if erro and r.returncode:
        parar("git %s falhou:\n%s" % (" ".join(args), r.stderr.decode("utf-8", "replace")))
    return r


def texto(onde, *args):
    return git(onde, *args).stdout.decode("utf-8", "replace").strip()


def parar(motivo):
    print("\nPAREI: " + motivo)
    sys.exit(1)


def passo(n, titulo, porque):
    print("\n%d. %s\n   Por quê: %s" % (n, titulo, porque))


def no_commit(commit, caminho):
    """O arquivo como estava no commit, ou None se não existia."""
    r = git(AQUI, "show", "%s:%s" % (commit, caminho), erro=False)
    return r.stdout.replace(b"\r\n", b"\n") if r.returncode == 0 else None


def arquivos(commit):
    return set(texto(AQUI, "ls-tree", "-r", "--name-only", commit, "--", PASTA).splitlines())


def juntar(do_jogo, base, novo):
    """Devolve o texto junto e quantos conflitos sobraram."""
    with tempfile.TemporaryDirectory() as t:
        nomes = []
        for nome, dados in (("jogo", do_jogo), ("antes", base), ("novo", novo)):
            Path(t, nome).write_bytes(dados)
            nomes.append(str(Path(t, nome)))
        r = subprocess.run(["git", "merge-file", "-p", "--diff3", "-L", "JOGO", "-L", "ANTES", "-L", "PROTOTIPO NOVO", *nomes],
                           capture_output=True)
    if r.returncode < 0 or r.returncode > 127:
        parar("git merge-file falhou: " + r.stderr.decode("utf-8", "replace"))
    return r.stdout, r.returncode


def planejar(jogo, base, novo):
    """Para cada arquivo: o que fazer e o conteúdo final. Nada é gravado aqui."""
    plano, conflitos = [], []
    antes, agora = arquivos(base), arquivos(novo)
    for c in sorted(agora | antes):
        alvo = jogo / c
        tem = alvo.read_bytes().replace(b"\r\n", b"\n") if alvo.exists() else None
        b, n = no_commit(base, c), no_commit(novo, c)
        if n is None:
            if tem is not None:
                plano.append((c, "saiu do protótipo; apague à mão se o jogo não usa", None))
        elif b == n:
            continue
        elif c.endswith(".uid") and tem is not None:
            continue  # o número de cada script é do jogo: trocar quebraria as cenas dele
        elif tem is None:
            if b is None:
                plano.append((c, "novo", n))
            else:
                conflitos.append((c, "o jogo apagou, e aqui ele mudou"))
        elif tem == n:
            continue
        else:
            junto, k = juntar(tem, b or b"", n)
            plano.append((c, "%d conflito(s)" % k if k else "junto, sem conflito", junto))
            if k:
                linhas = [str(i) for i, l in enumerate(junto.split(b"\n"), 1) if l.startswith(b"<<<<<<< ")]
                conflitos.append((c, "resolva nas linhas " + ", ".join(linhas)))
    return plano, conflitos


def conferir(jogo, plano):
    """As adaptações do jogo continuam no resultado?"""
    prontos = {c: d for c, _, d in plano if d is not None}
    faltas = 0
    for nome, trecho, deve, porque in ADAPTACOES:
        c = PASTA + "/" + nome
        dados = prontos[c] if c in prontos else (jogo / c).read_bytes()
        certo = (trecho.encode() in dados) == deve
        faltas += not certo
        print("   [%s] %s: %s %s (%s)" % ("ok" if certo else "FALHA", nome, "tem" if deve else "não tem", trecho, porque))
    return faltas


def rodar(base, nome, args, precisa):
    try:
        r = subprocess.run(base + args, capture_output=True, timeout=400)
        saida = (r.stdout + r.stderr).decode("utf-8", "replace")
        ok = r.returncode == 0 and (precisa is None or precisa in saida and "SCRIPT ERROR" not in saida)
    except subprocess.TimeoutExpired:
        saida, ok = "passou de 400 segundos", False
    return nome, ok, saida


def testar(jogo, godot):
    """Prepara os arquivos e depois roda, ao mesmo tempo, o grupo do protótipo e o robô."""
    base = [str(Path(godot).resolve()), "--headless", "--path", str(jogo)]
    feitos = [rodar(base, "preparar os arquivos", ["--import"], None)]
    if feitos[0][1]:
        with ThreadPoolExecutor() as fila:
            feitos += fila.map(lambda p: rodar(base, *p), [
                ("teste do jogo", ["--fixed-fps", "60", "--quit-after", "80000", "res://testes/teste.tscn", "--", PASTA], "15 minutos"),
                ("robô até a ordenhadeira", ["--fixed-fps", "60", "res://prototipo/robo.tscn", "--", "ritmo=0.25"], "Ordenhadeira"),
            ])
    for nome, ok, saida in feitos:
        print("   [%s] %s" % ("ok" if ok else "FALHA", nome))
        if not ok:
            print("\n".join("      " + l for l in saida.splitlines()[-25:]))
        elif nome.startswith("robô"):
            print("\n".join("      " + l for l in saida.splitlines() if re.match(r"^(\d\d:\d\d|Tempo)", l)))
    return all(ok for _, ok, _ in feitos)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path, help="a pasta do whey-to-a-million no seu computador")
    a.add_argument("--aplicar", action="store_true", help="cria o ramo e grava. Sem isto, só mostra")
    a.add_argument("--godot", default=os.environ.get("GODOT"), help="o Godot 4.7.2, para testar (ou a variável GODOT)")
    a.add_argument("--desde", help="commit do protótipo que o jogo já tem, se o ORIGEM.txt estiver errado")
    o = a.parse_args()
    jogo = o.jogo.resolve()

    passo(1, "Conferir as duas pastas", "misturar com trabalho não salvo dificulta desfazer.")
    if not (jogo / "scripts" / "rede.gd").exists() or not (jogo / PASTA / "jogo.gd").exists():
        parar("%s não parece o jogo na versão 0.34.0 ou mais nova." % jogo)
    if jogo == AQUI or "fechar_prototipo" not in (jogo / "scripts" / "rede.gd").read_text(encoding="utf-8"):
        parar("esta pasta é a do protótipo, ou o jogo está antes da 0.34.0. Atualize com git pull.")
    if Path(texto(jogo, "rev-parse", "--show-toplevel")).resolve() != jogo:
        parar("aponte para a pasta principal do repositório do jogo.")
    if texto(AQUI, "status", "--porcelain", "--", PASTA):
        parar("a pasta prototipo daqui tem mudanças sem commit. Só vai o que está em commit.")
    if texto(jogo, "status", "--porcelain", "--untracked-files=no"):
        parar("o jogo tem mudanças sem commit. Guarde antes, para poder desfazer.")
    if o.godot and not Path(o.godot).is_file():
        parar("não achei o Godot em %s" % o.godot)
    print("   ok")

    base = o.desde or PRIMEIRO
    marca = jogo / ORIGEM
    if not o.desde and marca.exists():
        m = re.search(r"commit: *([0-9a-f]{7,40})", marca.read_text(encoding="utf-8"))
        if not m:
            parar("não entendi o %s. Use --desde COMMIT." % ORIGEM)
        base = m.group(1)
    if git(AQUI, "cat-file", "-e", base + "^{commit}", erro=False).returncode:
        parar("não tenho o commit %s aqui. Rode git fetch --unshallow, ou git pull." % base)
    base, novo = texto(AQUI, "rev-parse", base), texto(AQUI, "rev-parse", "HEAD")
    passo(2, "Ver o que mudou desde a última vez", "leia os commits antes do código: eles dizem a intenção.")
    print("   o jogo tem %s, aqui está %s" % (base[:7], novo[:7]))
    if git(AQUI, "merge-base", "--is-ancestor", base, novo, erro=False).returncode:
        parar("o commit do jogo não vem antes deste. Esta cópia está atrasada? Rode git pull.")
    if base == novo or not texto(AQUI, "diff", "--name-only", base, novo, "--", PASTA):
        print("\nO jogo já está em dia. Nada a fazer.")
        return
    print("\n".join("   " + l for l in texto(AQUI, "log", "--reverse", "--format=%h %s", "%s..%s" % (base, novo), "--", PASTA).splitlines()))
    fora = [f for f in texto(AQUI, "diff", "--name-only", base, novo).splitlines() if f.split("/")[0] in ("scripts", "modelos", "imagens") or f == "project.godot"]
    if fora:
        print("   ATENÇÃO: também mudou fora da pasta prototipo, e isto NÃO vai junto:\n      " + "\n      ".join(fora))

    passo(3, "Juntar em três vias", "copiar por cima apagaria o que o jogo adaptou, como a volta para a fazenda.")
    plano, conflitos = planejar(jogo, base, novo)
    for c, que, _ in plano:
        print("   %-26s %s" % (c, que))
    for c, que in conflitos:
        print("   CONFLITO %s: %s" % (c, que))

    passo(4, "Conferir as adaptações do jogo", "juntar sem conflito não garante que o sentido continuou certo.")
    faltas = conferir(jogo, plano)

    if not o.aplicar:
        print("\nFoi só um ensaio: nada mudou. Para valer, repita com --aplicar.")
        sys.exit(1 if conflitos or faltas else 0)

    ramo = "prototipo-" + novo[:7]
    passo(5, "Gravar em um ramo novo", "a main continua funcionando até você aprovar.")
    if git(jogo, "rev-parse", "--verify", "-q", "refs/heads/" + ramo, erro=False).returncode == 0:
        parar("o ramo %s já existe. Continue nele, ou apague-o se quiser recomeçar." % ramo)
    de = texto(jogo, "rev-parse", "--abbrev-ref", "HEAD")
    git(jogo, "switch", "-c", ramo)
    for c, _, dados in plano:
        if dados is not None:
            (jogo / c).parent.mkdir(parents=True, exist_ok=True)
            (jogo / c).write_bytes(dados)
    marca.write_bytes(("De onde veio esta pasta. O producao/levar_para_o_jogo.py do protótipo lê e atualiza este arquivo.\n"
                       "repositorio: https://github.com/pedromberg-crypto/whey-prototipo-15-minutos\ncommit: %s\n" % novo).encode())
    print("   ramo %s, a partir de %s" % (ramo, de))
    if conflitos or faltas:
        print("\nFALTA RESOLVER o que está marcado acima. No arquivo, JOGO é o que você tinha, ANTES é a base e PROTOTIPO NOVO é o que chegou."
              "\nFique com a intenção dos dois lados, apague as marcas e teste.")
        sys.exit(1)

    passo(6, "Testar", "o teste mostra que a fazenda, o relógio e o dinheiro do jogo não foram tocados.")
    passou = True
    if o.godot:
        passou = testar(jogo, o.godot)
    else:
        print("   pulei: sem --godot. Depois rode os testes do jogo:\n   GODOT=/caminho/do/godot sh testes/rodar.sh")

    passo(7, "O que fica com você", "publicar chega a todos os jogadores: quem decide é uma pessoa.")
    print("   - git diff, para ler tudo\n   - jogar: menu dos modos, PRIMEIROS 15 MINUTOS (TESTE)"
          "\n   - rodar todos os testes: sh testes/rodar.sh"
          "\n   - commit no ramo %s e juntar na main"
          "\n   - na hora de publicar: config/version em project.godot e site/novidades.json"
          "\n   Para desistir antes do commit: git restore prototipo, git clean -n prototipo para ver os arquivos novos, git switch %s" % (ramo, de))
    sys.exit(0 if passou else 1)


if __name__ == "__main__":
    main()
