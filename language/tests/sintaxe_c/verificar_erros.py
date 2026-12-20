"""Testa a sintaxe v2 (`/* forja v2 */`) contra o compilador: erros, recusas e prefixos.

Uso:
    python verificar_erros.py --forja <exe absoluto> [--prefixos] [--passo N] [--so <trecho>]

Grupos:
    erros     erros\\*.v2.fj: rc 1, codigo Exxxx da linha `// erro esperado: CODIGO | trecho`
    recusas   migrate de arquivo v2 sai com rc 0, `sem_trocas` e nao altera o arquivo (o fmt formata a v2: tests\\sintaxe_c\\fmt_v2; o edit edita a v2: espelho_v2 --suite editar; o fix corrige a v2: verificar_fix_v2.py)
    prefixos  (so com --prefixos) cada corte por linha e a cada N bytes dos pares\\*.v2.fj:
              `check` sai com 0 ou 1, nunca 3, nunca trava (10 s por corte)
Sai com 1 se algum teste falhar. Pasta temporaria comeca com fj_prova_.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PASTA_SINTAXE = Path(__file__).resolve().parent
PASTA_ERROS = PASTA_SINTAXE / "erros"
PASTA_PARES = PASTA_SINTAXE / "pares"
PASTA_AUX = PASTA_PARES / "aux_v1"
SUFIXO_V2 = ".v2.fj"
PREFIXO_TEMP = "fj_prova_sintaxe_c_"
TIMEOUT_S = 10
TRECHO_SAIDA = 200
PADRAO_ESPERADO = re.compile(r"^// erro esperado: (E\d{4})(?: \| (.*))?$")
FONTE_VALIDO = PASTA_PARES / "08_if_while.v2.fj"
FONTE_COM_ERRO = PASTA_ERROS / "42_falta_ponto_virgula.v2.fj"
RECUSAS = [
    ["migrate", "a.fj"],
    ["migrate", "a.fj", "--aplicar"],
]


def RodarForja(Forja, Pasta, Argumentos):
    """Roda o forja por subprocess; devolve (rc, stdout texto, stderr texto)."""
    try:
        Saida = subprocess.run(
            [Forja, *Argumentos],
            cwd=Pasta,
            capture_output=True,
            timeout=TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        return -1, "", f"tempo esgotado ({TIMEOUT_S} s)"
    return Saida.returncode, Saida.stdout.decode("utf-8", "replace"), Saida.stderr.decode("utf-8", "replace")


def PrepararPasta(Dados, ComAux):
    """Cria pasta temporaria propria com o conteudo como a.fj (e aux, se pedido)."""
    Pasta = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    (Pasta / "a.fj").write_bytes(Dados)
    if ComAux and PASTA_AUX.is_dir():
        shutil.copytree(PASTA_AUX, Pasta, dirs_exist_ok=True)
    return Pasta


def ResumirSaida(Rc, Saida, Erro):
    """Trecho curto da saida para a mensagem de falha."""
    Texto = ((Saida or "") + " " + (Erro or "")).strip().replace("\n", " ")
    return f"rc={Rc} {Texto[:TRECHO_SAIDA]}"


def CodigoDaSaida(Saida):
    """Codigo Exxxx do JSON de erro do forja, ou None."""
    try:
        Primeira = Saida.strip().splitlines()[0]
        return json.loads(Primeira).get("codigo")
    except (ValueError, AttributeError, IndexError):
        return None


def LerEsperado(Arquivo):
    """Le a linha `// erro esperado: CODIGO | trecho` (ate a linha 3)."""
    for Linha in Arquivo.read_text(encoding="utf-8").splitlines()[:3]:
        Casa = PADRAO_ESPERADO.match(Linha)
        if Casa:
            return Casa.group(1), (Casa.group(2) or "")
    return None, ""


def TestarErro(Forja, Arquivo):
    """Um erro v2: rc 1, codigo e trecho esperados. Devolve (ok, detalhe)."""
    Codigo, Trecho = LerEsperado(Arquivo)
    if Codigo is None:
        return False, "sem linha `// erro esperado:`"
    Pasta = PrepararPasta(Arquivo.read_bytes(), ComAux=False)
    try:
        Rc, Saida, Erro = RodarForja(Forja, Pasta, ["check", "a.fj"])
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    if Rc != 1:
        return False, f"rc={Rc} (esperado 1) {ResumirSaida(Rc, Saida, Erro)}"
    Obtido = CodigoDaSaida(Saida)
    if Obtido != Codigo:
        return False, f"codigo {Obtido}, esperado {Codigo}: {ResumirSaida(Rc, Saida, Erro)}"
    if Trecho and Trecho not in Saida:
        return False, f"trecho '{Trecho}' ausente: {ResumirSaida(Rc, Saida, Erro)}"
    return True, ""


def Sha256Arquivo(Arquivo):
    return hashlib.sha256(Arquivo.read_bytes()).hexdigest()


def TestarRecusa(Forja, Fonte, Argumentos):
    """Desde a 0.54.0, migrate de arquivo ja v2 sai com rc 0 e `sem_trocas`, sem mexer no arquivo."""
    Pasta = PrepararPasta(Fonte.read_bytes(), ComAux=False)
    try:
        (Pasta / "ops.json").write_text("[]", encoding="utf-8")
        Antes = Sha256Arquivo(Pasta / "a.fj")
        Rc, Saida, Erro = RodarForja(Forja, Pasta, Argumentos)
        Depois = Sha256Arquivo(Pasta / "a.fj")
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    if Antes != Depois:
        return False, f"{' '.join(Argumentos)} alterou o arquivo"
    if Rc != 0:
        return False, f"{' '.join(Argumentos)} rc={Rc} (esperado 0, sem trocas): {ResumirSaida(Rc, Saida, Erro)}"
    if "sem_trocas" not in Saida + Erro:
        return False, f"{' '.join(Argumentos)} sem 'sem_trocas' no relatorio: {ResumirSaida(Rc, Saida, Erro)}"
    return True, ""


def CortesDoArquivo(Dados, Passo):
    """Posicoes de corte: fim de cada linha e a cada `Passo` bytes (inclui 0 e o fim)."""
    Cortes = {0, len(Dados)}
    Pos = 0
    for Linha in Dados.split(b"\n"):
        Pos += len(Linha) + 1
        Cortes.add(min(Pos, len(Dados)))
    Cortes.update(range(0, len(Dados) + 1, Passo))
    return sorted(Cortes)


def TestarPrefixo(Forja, Prefixo):
    """Um corte: check deve sair com 0 ou 1, sem travar. Devolve (ok, detalhe)."""
    Pasta = PrepararPasta(Prefixo, ComAux=True)
    try:
        Rc, Saida, Erro = RodarForja(Forja, Pasta, ["check", "a.fj"])
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    if Rc in (0, 1):
        return True, ""
    return False, ResumirSaida(Rc, Saida, Erro)


def ListarErros(Trecho):
    return [A for A in sorted(PASTA_ERROS.glob("*" + SUFIXO_V2)) if not Trecho or Trecho in A.name]


def ListarPares(Trecho):
    return [A for A in sorted(PASTA_PARES.glob("*" + SUFIXO_V2)) if not Trecho or Trecho in A.name]


def RodarErros(Forja, Trecho):
    Falhas = []
    Arquivos = ListarErros(Trecho)
    for Arquivo in Arquivos:
        Ok, Detalhe = TestarErro(Forja, Arquivo)
        if not Ok:
            Falhas.append(f"erros/{Arquivo.name}: {Detalhe}")
    return len(Arquivos) - len(Falhas), Falhas


def RodarRecusas(Forja, Trecho):
    Falhas, Passou = [], 0
    Fontes = [FONTE_VALIDO, FONTE_COM_ERRO]
    for Fonte in Fontes:
        if Trecho and Trecho not in Fonte.name:
            continue
        for Argumentos in RECUSAS:
            Ok, Detalhe = TestarRecusa(Forja, Fonte, Argumentos)
            if Ok:
                Passou += 1
            else:
                Falhas.append(f"recusas/{Fonte.name}: {Detalhe}")
    return Passou, Falhas


def RodarPrefixos(Forja, Trecho, Passo):
    Falhas, Total = [], 0
    Tarefas = []
    for Par in ListarPares(Trecho):
        Dados = Par.read_bytes()
        for Corte in CortesDoArquivo(Dados, Passo):
            Tarefas.append((Par.name, Corte, Dados[:Corte]))
    Total = len(Tarefas)
    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as Piscina:
        Futuros = {Piscina.submit(TestarPrefixo, Forja, Prefixo): (Nome, Corte) for Nome, Corte, Prefixo in Tarefas}
        for Futuro in concurrent.futures.as_completed(Futuros):
            Ok, Detalhe = Futuro.result()
            if not Ok:
                Nome, Corte = Futuros[Futuro]
                Falhas.append(f"prefixos/{Nome} corte {Corte}: {Detalhe}")
    return Total - len(Falhas), Falhas, Total


def Main():
    sys.stdout.reconfigure(encoding="utf-8")
    Parser = argparse.ArgumentParser(description="Testa a sintaxe v2: erros, recusas e prefixos.")
    Parser.add_argument("--forja", required=True, help="caminho absoluto do forja.exe")
    Parser.add_argument("--prefixos", action="store_true", help="roda a robustez de prefixos dos pares")
    Parser.add_argument("--passo", type=int, default=1, help="bytes entre cortes no meio da linha (padrao 1)")
    Parser.add_argument("--so", default="", help="roda so os arquivos cujo nome contem este trecho")
    Args = Parser.parse_args()
    Forja = str(Path(Args.forja))

    FalhasTotais = []
    PassouErros, FalhasErros = RodarErros(Forja, Args.so)
    FalhasTotais += FalhasErros
    print(f"erros     passou {PassouErros}  falhou {len(FalhasErros)}")

    PassouRecusas, FalhasRecusas = RodarRecusas(Forja, Args.so)
    FalhasTotais += FalhasRecusas
    print(f"recusas   passou {PassouRecusas}  falhou {len(FalhasRecusas)}")

    if Args.prefixos:
        PassouPrefixos, FalhasPrefixos, Total = RodarPrefixos(Forja, Args.so, max(1, Args.passo))
        FalhasTotais += FalhasPrefixos
        print(f"prefixos  passou {PassouPrefixos}  falhou {len(FalhasPrefixos)}  (cortes {Total}, passo {Args.passo})")

    if FalhasTotais:
        print("divergencias:")
        for Linha in FalhasTotais[:20]:
            print("  " + Linha)
        if len(FalhasTotais) > 20:
            print(f"  ... mais {len(FalhasTotais) - 20}")
        return 1
    print("tudo passou")
    return 0


if __name__ == "__main__":
    sys.exit(Main())
