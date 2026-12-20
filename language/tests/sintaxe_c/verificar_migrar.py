"""Verifica o conversor de sintaxe F2 (`forja migrate --syntax v2|v1`) sobre as fixtures de migrar\\.

Uso:
    python verificar_migrar.py --forja <exe absoluto> [--so <trecho do nome>] [--corpus]

Fixtures (migrar\\NN_tema.fj e canon_*.fj), cada uma copiada para uma pasta temporaria
fj_prova_f2_* como a.fj (com pares\\aux_v1 ao lado). Nada e gravado na arvore real.
    (a) `migrate --syntax v2 --apply` sai 0
    (b) mesmo numero de linhas e os mesmos comentarios `//`, na mesma ordem
    (c) `forja ast --no-pos` do convertido igual ao do original
    (d) `forja run` do convertido com a mesma saida e o mesmo exit
    (e) `migrate --syntax v1 --apply` devolve os bytes originais; em canon_*: ast igual
        ao original (os bytes podem mudar: canon1)
    (f) `--dry-run` nao altera o arquivo
    sempre: ida(volta(ida(x))) == ida(x), byte a byte

Com --corpus: espelha forja_fj\\, tests\\ (sem tests\\sintaxe_c), vendor\\, exemplos_libs\\,
std\\, benchmark\\ e ..\\examples numa pasta temporaria (sem exe/o/pdb/zip e sem juncoes),
e roda as conferencias sem `run` em cada .fj, 8 por vez, timeout 30 s. Imprime totais:
convertidos, ida-e-volta iguais, ast iguais, nao convertiveis por motivo, falhas (ate 20).

Sai com 1 se alguma falha. O `migrate` ainda pode nao existir: nesse caso tudo falha
com a mensagem do forja (esperado antes da M1).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PASTA_SINTAXE_C = Path(__file__).resolve().parent
PASTA_MIGRAR = PASTA_SINTAXE_C / "migrar"
PASTA_AUX = PASTA_SINTAXE_C / "pares" / "aux_v1"
LANGUAGE = PASTA_SINTAXE_C.parents[1]
PREFIXO_TEMP = "fj_prova_f2_"
TIMEOUT_S = 30
PARALELO = 8
MAX_FALHAS = 20
TRECHO_ERRO = 200
EXT_IGNORADAS = {".exe", ".o", ".pdb", ".zip"}
ATRIBUTO_REPARSE = 0x400
RAIZES_CORPUS = ["forja_fj", "tests", "vendor", "exemplos_libs", "std", "benchmark"]
REF_V1 = LANGUAGE / "compiler" / "forja_0530.exe"  # oraculo v1: le a sintaxe antiga direto (0.53.0)


def Rodar(Forja, Args, Cwd):
    """Roda o forja na pasta Cwd. Devolve (exit, stdout, stderr); timeout = exit 124."""
    try:
        Proc = subprocess.run([str(Forja), *Args], cwd=str(Cwd), capture_output=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    return Proc.returncode, Proc.stdout.decode("utf-8", "replace"), Proc.stderr.decode("utf-8", "replace")


def Trecho(Texto):
    return " ".join(Texto.split())[:TRECHO_ERRO]


def Comentarios(Texto):
    """Corpo de cada `//` fora de texto literal, na ordem em que aparecem."""
    Lista = []
    for Linha in Texto.split("\n"):
        Dentro = False
        Pos = 0
        while Pos < len(Linha):
            Caractere = Linha[Pos]
            if Dentro:
                if Caractere == "\\":
                    Pos += 2
                    continue
                if Caractere == '"':
                    Dentro = False
            elif Caractere == '"':
                Dentro = True
            elif Linha.startswith("//", Pos):
                Lista.append(Linha[Pos + 2:].strip())
                break
            Pos += 1
    return Lista


def AstDeReferencia(Nome, Original):
    """AST do v1 pelo oraculo 0.53.0 (ultimo forja que le v1 direto; o forja atual so le v2).
    Copia temporaria, o original nao e tocado. Devolve (ast, erro)."""
    if not REF_V1.is_file():
        return None, f"falta o oraculo v1 {REF_V1}"
    Pasta = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    try:
        if PASTA_AUX.is_dir():
            shutil.copytree(PASTA_AUX, Pasta, dirs_exist_ok=True)  # o ast resolve imports: mesma pasta da conversao
        (Pasta / Nome).write_bytes(Original)
        Cod, Ast, Err = Rodar(REF_V1, ["ast", "--no-pos", Nome], Pasta)
        if Cod != 0:
            return None, f"ast do oraculo v1 saiu {Cod}: {Trecho(Err)}"
        return Ast, ""
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)


def Conferir(Forja, Dir, Nome, Original, Canon, Run):
    """Confere Dir/Nome (copia de trabalho; muda in place). Canon: True = fixture canon_*,
    False = volta byte a byte, None = corpus (volta exata ou canon1 pela ast).
    Devolve (falhas, info) com info = {volta_exata, ast_ok}."""
    Arq = Dir / Nome
    Falhas = []
    Info = {"volta_exata": False, "ast_ok": False}
    Ast0, ErroRef = AstDeReferencia(Nome, Original)
    if Ast0 is None:
        return [f"ast do original falhou: {ErroRef}"], Info
    Out0 = None
    if Run:
        Cod, Saida, _ = Rodar(REF_V1, ["run", Nome], Dir)
        Out0 = (Cod, Saida)
    Cod, _, Err = Rodar(Forja, ["migrate", "--syntax", "v2", "--dry-run", Nome], Dir)
    if Cod != 0:
        Falhas.append(f"(f) dry-run saiu {Cod}: {Trecho(Err)}")
    if Arq.read_bytes() != Original:
        Falhas.append("(f) dry-run alterou o arquivo")
    Cod, _, Err = Rodar(Forja, ["migrate", "--syntax", "v2", "--apply", Nome], Dir)
    if Cod != 0:
        return Falhas + [f"(a) migrate v2 --apply saiu {Cod}: {Trecho(Err)}"], Info
    Ida1 = Arq.read_bytes()
    Texto0, Texto1 = Original.decode("utf-8", "replace"), Ida1.decode("utf-8", "replace")
    if Texto1.count("\n") != Texto0.count("\n"):
        Falhas.append(f"(b) linhas {Texto0.count(chr(10))} -> {Texto1.count(chr(10))}")
    if Comentarios(Texto0) != Comentarios(Texto1):
        Falhas.append("(b) comentarios // diferem do original")
    Cod, Ast1, _ = Rodar(Forja, ["ast", "--no-pos", Nome], Dir)
    if Cod != 0 or Ast1 != Ast0:
        Falhas.append("(c) ast do convertido difere do original")
    else:
        Info["ast_ok"] = True
    if Run:
        Cod, Saida, _ = Rodar(Forja, ["run", Nome], Dir)
        if (Cod, Saida) != Out0:
            Falhas.append(f"(d) run do convertido: exit {Cod} (original {Out0[0]}) ou saida diferente")
    Cod, _, Err = Rodar(Forja, ["migrate", "--syntax", "v1", "--apply", Nome], Dir)
    if Cod != 0:
        return Falhas + [f"(e) migrate v1 --apply saiu {Cod}: {Trecho(Err)}"], Info
    Volta = Arq.read_bytes()
    Info["volta_exata"] = Volta == Original
    if Canon or (Canon is None and not Info["volta_exata"]):
        Cod, Ast2, _ = Rodar(REF_V1, ["ast", "--no-pos", Nome], Dir)
        if Cod != 0 or Ast2 != Ast0:
            Falhas.append("(e) volta (canon1): ast difere do original")
    elif Volta != Original:
        Falhas.append("(e) volta v1 nao devolve os bytes originais")
    Cod, _, Err = Rodar(Forja, ["migrate", "--syntax", "v2", "--apply", Nome], Dir)
    if Cod != 0:
        Falhas.append(f"(e) nova ida saiu {Cod}: {Trecho(Err)}")
    elif Arq.read_bytes() != Ida1:
        Falhas.append("ida(volta(ida(x))) difere de ida(x)")
    return Falhas, Info


def ConverterAuxiliares(Forja, Pasta):
    """Modulos auxiliares (pares/aux_v1) sao v1 sem marca e o forja atual so le v2: cada um
    vai para v2 SO na copia temporaria. Falha de conversao levanta erro (vira falha da fixture)."""
    for Aux in sorted(Pasta.rglob("*.fj")):
        Relativo = Aux.relative_to(Pasta).as_posix()
        if Relativo == "a.fj":
            continue  # a fixture em teste nao e convertida aqui (o original e a referencia)
        Cod, _, Err = Rodar(Forja, ["migrate", "--syntax", "v2", "--apply", Relativo], Pasta)
        if Cod != 0:
            raise RuntimeError(f"auxiliar {Aux.name} nao convertido (exit {Cod}): {Trecho(Err)}")


def Fixtures(Forja, Filtro):
    Alvos = sorted(p for p in PASTA_MIGRAR.glob("*.fj") if not Filtro or Filtro in p.name)
    if not Alvos:
        print("nenhuma fixture encontrada")
        return 1

    def UmaFixture(Fonte):
        PastaTemp = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
        try:
            if PASTA_AUX.is_dir():
                shutil.copytree(PASTA_AUX, PastaTemp, dirs_exist_ok=True)
            shutil.copyfile(Fonte, PastaTemp / "a.fj")
            try:
                ConverterAuxiliares(Forja, PastaTemp)
                Falhas, _ = Conferir(Forja, PastaTemp, "a.fj", Fonte.read_bytes(),
                                     Fonte.name.startswith("canon_"), True)
            except Exception as Erro:  # noqa: BLE001 - relato, nao derruba a prova
                Falhas = [f"excecao: {Erro}"]
            return Fonte.name, Falhas
        finally:
            shutil.rmtree(PastaTemp, ignore_errors=True)

    with ThreadPoolExecutor(PARALELO) as Pool:
        Resultados = list(Pool.map(UmaFixture, Alvos))
    Ruins = 0
    for Nome, Falhas in Resultados:
        if Falhas:
            Ruins += 1
            print(f"FALHA {Nome}")
            for Linha in Falhas:
                print(f"    {Linha}")
        else:
            print(f"ok    {Nome}")
    print(f"fixtures: {len(Resultados)}  ok: {len(Resultados) - Ruins}  falhas: {Ruins}")
    return 1 if Ruins else 0


def Reparse(Caminho):
    return bool(getattr(os.lstat(Caminho), "st_file_attributes", 0) & ATRIBUTO_REPARSE)


def Espelhar(Destino):
    """Copia as raizes do corpus para Destino, sem juncoes, sem tests\\sintaxe_c e sem binarios."""
    Excluido = (LANGUAGE / "tests" / "sintaxe_c").resolve()
    Mapa = [(LANGUAGE / Raiz, Destino / "language" / Raiz) for Raiz in RAIZES_CORPUS]
    Mapa.append((LANGUAGE.parent / "examples", Destino / "examples"))
    for Origem, Alvo in Mapa:
        if not Origem.is_dir():
            continue
        for Atual, Pastas, Arquivos in os.walk(Origem):
            Atual = Path(Atual)
            Pastas[:] = [p for p in Pastas
                         if not Reparse(Atual / p) and (Atual / p).resolve() != Excluido]
            Rel = Atual.relative_to(Origem)
            (Alvo / Rel).mkdir(parents=True, exist_ok=True)
            for Nome in Arquivos:
                Fonte = Atual / Nome
                if Fonte.suffix.lower() in EXT_IGNORADAS or Reparse(Fonte):
                    continue
                shutil.copy2(Fonte, Alvo / Rel / Nome)


def EstadoMigracao(Forja, Dir, Nome):
    Cod, Saida, Err = Rodar(Forja, ["migrate", "--syntax", "v2", "--json", "--dry-run", Nome], Dir)
    try:
        Dados = json.loads(Saida)
        Item = Dados["arquivos"][0] if "arquivos" in Dados else Dados
        return Item.get("estado", "desconhecido"), Item.get("motivo") or ""
    except (ValueError, KeyError, IndexError, TypeError):
        return "saida_invalida", Trecho(Err or Saida) or f"exit {Cod}"


def ConferirCorpus(Forja, Arq):
    Dir, Nome = Arq.parent, Arq.name
    try:
        Estado, Motivo = EstadoMigracao(Forja, Dir, Nome)
        if Estado == "ja_na_sintaxe":
            return {"estado": "ja"}
        if Estado == "nao_convertivel":
            return {"estado": "nao", "motivo": Motivo or "sem motivo"}
        if Estado != "convertido":
            return {"estado": "falha", "falhas": [f"migrate: {Estado}: {Motivo}"]}
        Falhas, Info = Conferir(Forja, Dir, Nome, Arq.read_bytes(), None, False)
        if Falhas and Falhas[0].startswith("ast do original falhou"):
            return {"estado": "sem_comparacao", "motivo": Falhas[0]}
        return {"estado": "convertido", "falhas": Falhas, **Info}
    except Exception as Erro:  # noqa: BLE001
        return {"estado": "falha", "falhas": [f"excecao: {Erro}"]}


def Corpus(Forja):
    PastaTemp = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    try:
        Espelhar(PastaTemp)
        Arquivos = sorted(PastaTemp.rglob("*.fj"))
        with ThreadPoolExecutor(PARALELO) as Pool:
            Pares = list(Pool.map(lambda Caminho: (Caminho, ConferirCorpus(Forja, Caminho)), Arquivos))
        Convertidos = [Res for _, Res in Pares if Res["estado"] == "convertido"]
        Ok = [Res for Res in Convertidos if not Res["falhas"]]
        Exatas = sum(1 for Res in Ok if Res["volta_exata"])
        Asts = sum(1 for Res in Convertidos if Res["ast_ok"])
        Motivos = Counter(Res["motivo"] for _, Res in Pares if Res["estado"] == "nao")
        Falhas = [(Caminho.relative_to(PastaTemp), Linha) for Caminho, Res in Pares
                  if Res["estado"] in ("falha", "convertido") for Linha in Res.get("falhas", [])]
        print(f"arquivos .fj espelhados: {len(Arquivos)}")
        print(f"convertidos: {len(Convertidos)}  ida-e-volta iguais: {Exatas}  "
              f"volta canon1: {len(Ok) - Exatas}  ast iguais: {Asts}")
        print(f"ja na sintaxe v2: {sum(1 for _, Res in Pares if Res['estado'] == 'ja')}")
        print(f"sem comparacao (ast do original falha): {sum(1 for _, Res in Pares if Res['estado'] == 'sem_comparacao')}")
        print(f"nao convertiveis: {sum(Motivos.values())}")
        for Motivo, Qtd in Motivos.most_common():
            print(f"    {Qtd:5d}  {Motivo}")
        print(f"falhas: {len(Falhas)}")
        for Caminho, Linha in Falhas[:MAX_FALHAS]:
            print(f"    {Caminho}: {Linha}")
        return 1 if Falhas else 0
    finally:
        shutil.rmtree(PastaTemp, ignore_errors=True)


def Principal():
    Ap = argparse.ArgumentParser(description="Prova do conversor F2 (forja migrate).")
    Ap.add_argument("--forja", required=True, help="exe do forja, caminho absoluto")
    Ap.add_argument("--so", default="", help="so fixtures cujo nome contem este trecho")
    Ap.add_argument("--corpus", action="store_true", help="tambem roda o corpus espelhado")
    Args = Ap.parse_args()
    Forja = Path(Args.forja)
    if not Forja.is_absolute() or not Forja.is_file():
        print("--forja precisa ser o caminho absoluto de um exe existente")
        return 2
    Codigo = Fixtures(Forja, Args.so)
    if Args.corpus:
        Codigo = max(Codigo, Corpus(Forja))
    return Codigo


if __name__ == "__main__":
    sys.exit(Principal())
