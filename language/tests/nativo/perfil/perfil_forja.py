# -*- coding: utf-8 -*-
"""Perfil do compilador Forja (P24b do M4). Nao toca o compiler\\ original.

Copia o forja.exe oficial para %TEMP%\\forja_perfil\\ e mede a copia: grava resultados\\<data>.txt com o registro
"tempos" (oficial, mediana de 15 builds x64) de corpus_200000, corpus_20000 e 01_hello. Medir com a maquina quieta:
%TEMP%\\medindo_compilador.lock.
Desde a 0.3.0 nao ha compilador C na arvore: a amostragem de RIP (amostrador.c, so com a copia do construir.bat) saiu.

Uso:
    python -I tests\\nativo\\perfil\\perfil_forja.py [--forja-fonte <pasta compiler>]
Verificacao: python -I tests\\nativo\\perfil\\perfil_forja.py --selftest
Versao: 0.3.0
Changelog: 0.3.0 - F6: sem construir.bat nem compilador C; mede so (a) com o forja.exe oficial; sem amostragem.
           0.2.1 - 0.48.0: exemplos renomeados para ingles.
           0.2.0 - M4 P24b PLANO B: gprof sem dados na copia -pg; amostrador de RIP (amostrador.c) e agregador.
           0.1.0 - M4 P24b: primeira versao (copia -pg sem -s, etapas do registro tempos, gprof 3x).
"""

import argparse
import datetime
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

PastaAqui = Path(__file__).resolve().parent
sys.path.insert(0, str(PastaAqui))
import agregar_amostras as Agregador  # noqa: E402

RaizLanguage = PastaAqui.parents[2]
PastaResultados = PastaAqui / "resultados"
PastaTrabalho = Path(os.environ["TEMP"]) / "forja_perfil"
ArquivoLock = Path(os.environ["TEMP"]) / "medindo_compilador.lock"
Gerado = RaizLanguage / "benchmark" / "corpus" / "gerado"
Corpus = {
    "corpus_200000": Gerado / "corpus_200000.fj",
    "corpus_20000": Gerado / "corpus_20000.fj",
    "01_hello": RaizLanguage.parent / "examples" / "01_hello.fj",
}
CAMPOS_TEMPOS = tuple(Etapa + "_ns" for Etapa in ("lex", "parse", "check", "ir", "bir", "isel", "regs", "codificar", "ligar", "escrever")) + ("outros_ns", "total_ns", "linhas")
REPETICOES, TIMEOUT = 15, 900


def Agora():
    return datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def Executar(Comando, Cwd):
    return subprocess.run([str(Parte) for Parte in Comando], cwd=Cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT)


def HashArvore(Pasta):
    """md5 de toda a arvore (caminho relativo + conteudo): prova que o compiler\\ original nao mudou."""
    Acumulado = hashlib.md5()
    for Arquivo in sorted(Path(Pasta).rglob("*")):
        if Arquivo.is_file():
            Acumulado.update(str(Arquivo.relative_to(Pasta)).encode("utf-8"))
            Acumulado.update(hashlib.md5(Arquivo.read_bytes()).digest())
    return Acumulado.hexdigest()


def LerRegistroTempos(Jsonl):
    """Registro tipo "tempos" do .debug.jsonl (um JSON por linha; medir_nativo.py faz o mesmo)."""
    for Linha in Jsonl.read_text(encoding="utf-8").splitlines():
        Registro = json.loads(Linha)
        if Registro.get("tipo") == "tempos":
            return Registro
    raise SystemExit("X0005 sem registro tempos em " + str(Jsonl))


def BuildComRegistro(Forja, Fonte, Saida):
    """Um build x64 com --debug-code tempos,json; devolve o registro tempos do <saida>.debug.jsonl."""
    Jsonl = Path(str(Saida) + ".debug.jsonl")
    Saida.unlink(missing_ok=True)
    Jsonl.unlink(missing_ok=True)
    Argumentos = [Forja, "build", "--modo", "exe", Fonte, "-o", Saida, "--backend", "x64", "--debug-code", "tempos,json"]
    Feito = Executar(Argumentos, Saida.parent)
    if Feito.returncode != 0 or not Jsonl.is_file():
        raise SystemExit("X0007 build " + Fonte.name + " saiu com " + str(Feito.returncode) + " (sem registro tempos)")
    return LerRegistroTempos(Jsonl)


def MedirEtapas(Forja, Trabalho):
    """(a) mediana de REPETICOES builds x64 de cada corpus, campo a campo do registro tempos."""
    Pasta = Trabalho / "etapas"
    Pasta.mkdir(parents=True, exist_ok=True)
    Medianas = {}
    for Nome, Fonte in Corpus.items():
        Registros = [BuildComRegistro(Forja, Fonte, Pasta / ("etapas_" + Nome + ".exe")) for _ in range(REPETICOES)]
        Medianas[Nome] = {Campo: statistics.median(Registro[Campo] for Registro in Registros) for Campo in CAMPOS_TEMPOS}
    return Medianas


def CabecalhoRelatorio(HashAntes, HashDepois):
    Situacao = "IGUAL" if HashAntes == HashDepois else "MUDOU!"
    return (f"PERFIL FORJA P24b (so etapas) - perfil_forja.py 0.3.0 - {Agora()}\n"
            f"compiler original md5 antes {HashAntes} depois {HashDepois} ({Situacao})")


def TabelaEtapas(Medianas):
    """(a) mediana por campo do registro tempos: ms nos campos _ns; linhas e contagem."""
    Linhas = ["(a) registro tempos, mediana de " + str(REPETICOES) + " builds x64 (ms)", "campo | " + " | ".join(Corpus)]
    for Campo in CAMPOS_TEMPOS:
        Fator = 1e-6 if Campo.endswith("_ns") else 1.0
        Linhas.append(f"{Campo:<11} | " + " | ".join(f"{Medianas[Nome][Campo] * Fator:>10.2f}" for Nome in Corpus))
    return "\n".join(Linhas)


def Medir(Fonte):
    """md5 do original -> copia do forja.exe oficial -> (a) etapas -> relatorio -> md5 de novo."""
    HashAntes = HashArvore(Fonte)
    shutil.rmtree(PastaTrabalho, ignore_errors=True)
    Oficial = PastaTrabalho / "oficial" / "forja.exe"
    Oficial.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(Fonte / "forja.exe", Oficial)
    Medianas = MedirEtapas(Oficial, PastaTrabalho)
    HashDepois = HashArvore(Fonte)
    Texto = "\n\n".join([CabecalhoRelatorio(HashAntes, HashDepois), TabelaEtapas(Medianas)])
    PastaResultados.mkdir(exist_ok=True)
    Arquivo = PastaResultados / (datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".txt")
    Arquivo.write_text(Texto, encoding="utf-8")
    print(Texto + "\nRESULTADO: " + str(Arquivo))
    if HashAntes != HashDepois:
        raise SystemExit("X0006 o compiler original mudou durante a medida")
    return 0


def Principal():
    Parser = argparse.ArgumentParser(description="Perfil do compilador Forja (P24b do M4, so etapas).")
    Parser.add_argument("--forja-fonte", help="pasta compiler com o forja.exe a medir (padrao: language\\compiler)")
    Parser.add_argument("--selftest", action="store_true", help="prova o agregador e a tabela com texto sintetico")
    Args = Parser.parse_args()
    if Args.selftest:
        Agregador.AutoTeste()
        return 0
    Fonte = Path(Args.forja_fonte).resolve() if Args.forja_fonte else RaizLanguage / "compiler"
    if ArquivoLock.exists():
        raise SystemExit("X0004 outro agente esta medindo: " + str(ArquivoLock))
    ArquivoLock.write_text(Agora(), encoding="utf-8")
    try:
        return Medir(Fonte)
    finally:
        ArquivoLock.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(Principal())
