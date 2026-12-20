# conferir_fmt_v2.py -- prova o `forja fmt` nativo na sintaxe v2 (fatia B do plano F3a)
"""Duas provas, sempre em copias em %TEMP% (o repositorio so e lido):

  casos    cada <nome>.antes.fj desta pasta: `fmt --stdin` da byte a byte <nome>.depois.fj; fmt(depois) == depois;
           `ast --no-pos` igual antes e depois; comentarios byte a byte.
  corpus   (--corpus) todo .fj v1 ja canonico de std, vendor e examples, convertido com `migrate --syntax v2 --apply`:
           sai canonico no fmt v2; desindentado, o fmt o reconstroi; `ast --no-pos` e comentarios iguais.

Uso: python tests\\sintaxe_c\\fmt_v2\\conferir_fmt_v2.py --forja <forja.exe> [--corpus] [--detalhes N]
Saida: totais por prova e ate N diferencas; exit 0 = tudo certo, 1 = ha diferenca, 2 = nada a conferir.
Versao: 0.1.0
Changelog: 0.1.0 - primeira versao (casos escritos a mao e corpus convertido).
Verificacao: python tests\\sintaxe_c\\fmt_v2\\conferir_fmt_v2.py --forja compiler\\forja_f3.exe --corpus
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LANG = PASTA.parents[2]
PREFIXO_TEMP = "fj_prova_f3b_"
PASTAS_CORPUS = ("std", "vendor", "..\\examples")
TEMPO_MAX = 120
LEXEMA = re.compile(rb'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|//[^\n]*|/\*.*?\*/', re.DOTALL)


def Rodar(Forja, Argumentos, Entrada=None):
    Extra = {"input": Entrada} if Entrada is not None else {"stdin": subprocess.DEVNULL}
    Proc = subprocess.run([str(Forja), *Argumentos], capture_output=True, timeout=TEMPO_MAX, **Extra)
    return Proc.returncode, Proc.stdout, Proc.stderr


def Comentarios(Texto):
    return [M.rstrip() if M.startswith(b"//") else M for M in LEXEMA.findall(Texto) if M[:1] == b"/"]


def Arvore(Forja, Arquivo, Texto):
    Arquivo.write_bytes(Texto)
    Rc, Saida, Err = Rodar(Forja, ["ast", "--no-pos", str(Arquivo)])
    return Rc, Saida.replace(str(Arquivo).encode(), b"<ARQ>"), Err.replace(str(Arquivo).encode(), b"<ARQ>")


def Desindentar(Texto):
    """Tira o recuo de cada linha, fora de comentario /* */ de varias linhas."""
    Dentro = [M.span() for M in LEXEMA.finditer(Texto) if M.group().startswith(b"/*") and b"\n" in M.group()]
    Saida, Pos = [], 0
    for Linha in Texto.split(b"\n"):
        Miolo = any(Ini < Pos < Fim for Ini, Fim in Dentro)
        Saida.append(Linha if Miolo else Linha.lstrip(b" \t"))
        Pos += len(Linha) + 1
    return b"\n".join(Saida)


def PrimeiraDiferenca(A, B):
    La, Lb = A.split(b"\n"), B.split(b"\n")
    for I in range(max(len(La), len(Lb))):
        X = La[I] if I < len(La) else b"<fim>"
        Y = Lb[I] if I < len(Lb) else b"<fim>"
        if X != Y:
            return f"linha {I + 1}: esperado={X[:90]!r} saiu={Y[:90]!r}"
    return "?"


def Formatar(Forja, Texto):
    Rc, Saida, Err = Rodar(Forja, ["fmt", "--stdin"], Texto)
    return (Saida, "") if Rc == 0 else (None, f"fmt rc={Rc}: {Err[:200]!r}")


def ConferirSaida(Forja, Entrada, Esperado, Temp):
    """Falhas de `fmt(Entrada)` contra Esperado, ast e comentarios."""
    Saiu, Erro = Formatar(Forja, Entrada)
    if Saiu is None:
        return [Erro]
    Falhas = []
    if Saiu != Esperado:
        Falhas.append("texto " + PrimeiraDiferenca(Esperado, Saiu))
    if Comentarios(Saiu) != Comentarios(Entrada):
        Falhas.append("comentarios mudaram")
    if Arvore(Forja, Temp, Entrada) != Arvore(Forja, Temp, Saiu):
        Falhas.append("ast mudou")
    return Falhas


def ConferirCaso(Forja, Antes, Raiz):
    Depois = Antes.with_name(Antes.name.replace(".antes.fj", ".depois.fj")).read_bytes()
    ArquivoAst = Raiz / Antes.name
    Falhas = ConferirSaida(Forja, Antes.read_bytes(), Depois, ArquivoAst)
    DeNovo, Erro = Formatar(Forja, Depois)
    if DeNovo != Depois:
        Falhas.append("nao idempotente: " + (Erro or PrimeiraDiferenca(Depois, DeNovo)))
    return Falhas


def CanonicoV1(Forja, Arquivo):
    Rc, _, _ = Rodar(Forja, ["fmt", str(Arquivo)])
    return Rc == 0


def PrepararCorpus(Forja, Raiz):
    """Copia o corpus, separa os v1 canonicos e os converte. Devolve (convertidos, nao convertidos)."""
    Alvos = []
    for Nome in PASTAS_CORPUS:
        Origem = (LANG / Nome).resolve()
        Destino = Raiz / Origem.name
        shutil.copytree(Origem, Destino, ignore=shutil.ignore_patterns("*.exe", "*.o", "*.dll", "*.a", "*.lib"))
        Alvos += sorted(Destino.rglob("*.fj"))
    with ThreadPoolExecutor(8) as Pool:
        Canonicos = [A for A, Ok in zip(Alvos, Pool.map(lambda A: CanonicoV1(Forja, A), Alvos)) if Ok]

    def Converter(Arquivo):
        Rc, Saida, _ = Rodar(Forja, ["migrate", "--syntax", "v2", "--apply", "--json", str(Arquivo)])
        return Rc == 0 and not json.loads(Saida.decode("utf-8", "replace")).get("nao_convertiveis", 0)

    with ThreadPoolExecutor(8) as Pool:
        Feitos = list(Pool.map(Converter, Canonicos))
    return [A for A, Ok in zip(Canonicos, Feitos) if Ok], [A for A, Ok in zip(Canonicos, Feitos) if not Ok]


def ConferirConvertido(Forja, Arquivo):
    Texto = Arquivo.read_bytes()
    ArquivoAst = Arquivo.with_name("fj_saida_" + Arquivo.name)
    Falhas = ["canonico: " + F for F in ConferirSaida(Forja, Texto, Texto, ArquivoAst)]
    Falhas += ["desindentado: " + F for F in ConferirSaida(Forja, Desindentar(Texto), Texto, ArquivoAst)]
    ArquivoAst.unlink(missing_ok=True)
    return Falhas


def Principal():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    Ap = argparse.ArgumentParser(description="Prova o fmt nativo na sintaxe v2.")
    Ap.add_argument("--forja", required=True)
    Ap.add_argument("--corpus", action="store_true")
    Ap.add_argument("--detalhes", type=int, default=15)
    A = Ap.parse_args()
    Forja = Path(A.forja).resolve()
    Raiz = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    try:
        Casos = sorted(PASTA.glob("*.antes.fj"))
        if not Casos:
            print("nenhum caso")
            return 2
        Ruins = [(C.name, F) for C in Casos for F in [ConferirCaso(Forja, C, Raiz)] if F]
        print(f"casos: {len(Casos)}, com diferenca: {len(Ruins)}")
        if A.corpus:
            Convertidos, Recusados = PrepararCorpus(Forja, Raiz)
            with ThreadPoolExecutor(8) as Pool:
                Resultados = list(Pool.map(lambda Arq: ConferirConvertido(Forja, Arq), Convertidos))
            RuinsCorpus = [(str(Arq.relative_to(Raiz)), F) for Arq, F in zip(Convertidos, Resultados) if F]
            print(f"corpus: {len(Convertidos)} convertidos, {len(Recusados)} que o migrate recusa, com diferenca: {len(RuinsCorpus)}")
            Ruins += RuinsCorpus
        for Nome, Falhas in Ruins[:A.detalhes]:
            print(f"  - {Nome}: {'; '.join(Falhas)[:300]}")
        return 1 if Ruins else 0
    finally:
        shutil.rmtree(Raiz, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(Principal())
