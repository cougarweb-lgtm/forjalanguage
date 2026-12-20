"""Conferidor de coluna v2: R0006 e R0005 apontam a linha:coluna do token certo.

  --forja <exe>    compilador usado (ex.: a copia de forja_f3.exe)

Para cada caso de tests\\sintaxe_c\\coluna_v2\\*.fj:
  - `build --release` + execucao: exige codigo, linha e exit 101 (o release nao mostra coluna);
  - `build` (dev) + execucao: exige codigo, linha e coluna (o dev emite coluna no diagnostico de execucao).
Coluna esperada = posicao (1-based) de `marca` na linha + `deslocamento` + 1, ou seja, o token marcado no fonte.

Saida: uma linha por checagem; exit 0 so com todas OK.
Versao 0.1.0 (20/12/2026) - prova de coluna da sintaxe v2.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent / "coluna_v2"
EXIT_RUNTIME = 101
TIMEOUT_BUILD = 120
TIMEOUT_EXECUCAO = 60
MODO_RELEASE = ["--release"]
MODO_DEV = []

CASOS = [
    {"arquivo": "indice_r0006.fj", "codigo": "R0006", "marca": "a[i]", "deslocamento": 1},
    # R0005 aponta o tipo depois do 'as' (mesma convencao da sintaxe v1).
    {"arquivo": "nulo_r0005.fj", "codigo": "R0005", "marca": " as ", "deslocamento": 4},
]


def Diagnostico(Texto: str) -> dict:
    """Primeiro JSON com campo codigo da saida; {} se nao houver."""
    for Linha in Texto.splitlines():
        if not Linha.startswith("{"):
            continue
        try:
            Dado = json.loads(Linha)
        except json.JSONDecodeError:
            continue
        if "codigo" in Dado:
            return Dado
    return {}


def BuildEExecutar(Forja: Path, Fonte: Path, Modo: list, Exe: Path) -> tuple:
    """(rc da execucao, texto da execucao, diagnostico); rc None se o build nao gerou o exe."""
    Build = subprocess.run([str(Forja), "build", *Modo, str(Fonte), "-o", str(Exe)], capture_output=True, text=True, timeout=TIMEOUT_BUILD, stdin=subprocess.DEVNULL)
    if Build.returncode != 0 or not Exe.is_file():
        return None, f"build rc={Build.returncode}: {Build.stdout[-200:]}", {}
    Run = subprocess.run([str(Exe)], capture_output=True, text=True, timeout=TIMEOUT_EXECUCAO, stdin=subprocess.DEVNULL)
    Texto = Run.stdout + Run.stderr
    return Run.returncode, Texto, Diagnostico(Texto)


def ChecarModo(Diag: dict, Rc, Codigo: str, Linha: int, Coluna: int) -> list:
    """Checagens de um modo: (rotulo, ok, detalhe). Sem coluna no diagnostico (release), so codigo e linha."""
    Resultado = [
        ("codigo e linha", Rc == EXIT_RUNTIME and Diag.get("codigo") == Codigo and Diag.get("linha") == Linha, f"codigo={Diag.get('codigo')} linha={Diag.get('linha')} rc={Rc}"),
    ]
    if "coluna" in Diag:
        Resultado.append(("coluna", Diag["coluna"] == Coluna, f"esperada={Coluna} obtida={Diag['coluna']}"))
    return Resultado


def ConferirCaso(Forja: Path, Caso: dict, Pasta: Path) -> list:
    """Checagens de um caso: release (codigo, linha, coluna se emitida) e dev (codigo, linha, coluna)."""
    Fonte = AQUI / Caso["arquivo"]
    Linhas = Fonte.read_text(encoding="utf-8").splitlines()
    Numeros = [Numero for Numero, Texto in enumerate(Linhas, 1) if Caso["marca"] in Texto]
    if len(Numeros) != 1:
        raise ValueError(f"{Caso['arquivo']}: marca {Caso['marca']!r} aparece {len(Numeros)} vezes, esperado 1")
    Linha = Numeros[0]
    Coluna = Linhas[Linha - 1].index(Caso["marca"]) + Caso["deslocamento"] + 1
    Nome = Caso["arquivo"]
    Resultados = []
    RcRelease, _, DiagRelease = BuildEExecutar(Forja, Fonte, MODO_RELEASE, Pasta / f"{Fonte.stem}_release.exe")
    for Rotulo, Ok, Detalhe in ChecarModo(DiagRelease, RcRelease, Caso["codigo"], Linha, Coluna):
        Resultados.append((f"{Nome} release {Rotulo}", Ok, Detalhe))
    RcDev, _, DiagDev = BuildEExecutar(Forja, Fonte, MODO_DEV, Pasta / f"{Fonte.stem}_dev.exe")
    for Rotulo, Ok, Detalhe in ChecarModo(DiagDev, RcDev, Caso["codigo"], Linha, Coluna):
        Resultados.append((f"{Nome} dev {Rotulo}", Ok, Detalhe))
    return Resultados


def Main() -> int:
    Parser = argparse.ArgumentParser(description="Conferidor de coluna v2 (R0006 e R0005).")
    Parser.add_argument("--forja", required=True)
    Args = Parser.parse_args()
    Forja = Path(Args.forja).resolve()
    Falhas = 0
    Total = 0
    with tempfile.TemporaryDirectory(prefix="fj_coluna_v2_") as Pasta:
        for Caso in CASOS:
            for Rotulo, Ok, Detalhe in ConferirCaso(Forja, Caso, Path(Pasta)):
                Total += 1
                Falhas += 0 if Ok else 1
                print(f"{Rotulo}: {'OK' if Ok else 'FALHA'} ({Detalhe})")
    print(f"conferir_coluna: {Total - Falhas}/{Total} checagens OK")
    return 0 if Falhas == 0 else 1


if __name__ == "__main__":
    sys.exit(Main())
