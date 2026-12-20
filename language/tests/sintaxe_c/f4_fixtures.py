"""F4 da sintaxe v2: converte os fixtures err_*.fj de tests/semantica, sintaxe e regressao com `forja migrate`.

Uso (a partir da pasta language):
  python tests\\sintaxe_c\\f4_fixtures.py --gravar-base BASE.json   check de todos os err_* (exit e lista)
  python tests\\sintaxe_c\\f4_fixtures.py --medir BASE.json         copia as pastas p/ %TEMP%\\fj_prova_f4_*, migra la e compara
  python tests\\sintaxe_c\\f4_fixtures.py --aplicar BASE.json       migra NO LUGAR os que passam na medida e ajusta a coluna do .esperado.jsonl
  python tests\\sintaxe_c\\f4_fixtures.py --conferir BASE.json      compara o estado atual com a base (so a coluna pode mudar)
Criterio da medida: linha 1 = `/* forja v2 */`, mesmo exit e mesma lista (codigo, arquivo, linha) do check de antes.
Versao 1.0.0 (20/12/2026). Depende de: nada (stdlib). Changelog: 1.0.0 criacao.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FORJA = RAIZ / "compiler" / "forja.exe"
PASTAS = ["semantica", "sintaxe", "regressao"]
CABECALHO = "/* forja v2 */"
TAMANHO_LOTE = 40
TRABALHADORES = 8


def ArquivosErr():
    return [Arq for Pasta in PASTAS for Arq in sorted((RAIZ / "tests" / Pasta).glob("err_*.fj"))]


def EhLink(Caminho):
    """Junction ou symlink (ex.: tests/semantica/vendor -> language/vendor): nao copia para a temp."""
    return Caminho.is_symlink() or os.path.isjunction(Caminho)


def IgnorarLinks(Diretorio, Nomes):
    return [Nome for Nome in Nomes if EhLink(Path(Diretorio) / Nome)]


def Chave(Caminho):
    return f"{Caminho.parent.name}/{Caminho.name}"


def Rodar(*Args):
    Processo = subprocess.run([str(FORJA), *map(str, Args)], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600, stdin=subprocess.DEVNULL)
    return Processo.returncode, Processo.stdout, Processo.stderr


def Check(Caminho):
    Codigo, Saida, _ = Rodar("check", Caminho)
    Lista = [json.loads(Linha) for Linha in Saida.splitlines() if Linha.startswith("{")]
    return {"exit": Codigo, "lista": [[D.get("codigo"), Path(D.get("arquivo", "")).name, D.get("linha"),
                                       D.get("coluna")] for D in Lista]}


def ChecarTodos(Caminhos):
    with ThreadPoolExecutor(max_workers=TRABALHADORES) as Pool:
        return list(Pool.map(Check, Caminhos))


def Migrar(Caminhos):
    """forja migrate --syntax v2 --apply em lotes (limite da linha de comando do Windows)."""
    for Inicio in range(0, len(Caminhos), TAMANHO_LOTE):
        Lote = [str(C) for C in Caminhos[Inicio:Inicio + TAMANHO_LOTE]]
        _, _, Erro = Rodar("migrate", "--syntax", "v2", *Lote, "--apply", "--json")
        if Erro.strip():
            print("migrate avisou:", Erro.strip()[:200])


def TemCabecalho(Caminho):
    return Caminho.read_text(encoding="utf-8", errors="replace").startswith(CABECALHO)


def GravarBase(Caminho_base):
    Arquivos = ArquivosErr()
    Resultados = ChecarTodos(Arquivos)
    Base = {"arquivos": {Chave(A): R for A, R in zip(Arquivos, Resultados)}}
    Caminho_base.write_text(json.dumps(Base, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"base: {len(Arquivos)} fixtures -> {Caminho_base}")


def Medir(Base):
    """Copia as pastas (so arquivos do nivel de cada pasta) p/ temp, migra la e compara. Devolve {chave: (ok, motivo)}."""
    PastaTemp = Path(tempfile.mkdtemp(prefix="fj_prova_f4_"))
    Copias = {}
    for Pasta in PASTAS:
        Destino = PastaTemp / Pasta
        Destino.mkdir(parents=True, exist_ok=True)
        for Origem in (RAIZ / "tests" / Pasta).iterdir():
            if EhLink(Origem) or Origem.name == ".claude":
                continue
            if Origem.is_file():
                shutil.copy2(Origem, Destino / Origem.name)
            else:
                shutil.copytree(Origem, Destino / Origem.name, ignore=IgnorarLinks, dirs_exist_ok=True)
    for Chav in Base["arquivos"]:
        Copias[Chav] = PastaTemp / Chav
    Migrar(list(Copias.values()))
    Chaves = list(Copias)
    Atuais = ChecarTodos([Copias[C] for C in Chaves])
    Medida = {}
    for Chav, Atual in zip(Chaves, Atuais):
        Dado = Base["arquivos"][Chav]
        if not TemCabecalho(Copias[Chav]):
            Medida[Chav] = (False, "nao converteu (sem cabecalho v2)")
        elif Atual["exit"] != Dado["exit"]:
            Medida[Chav] = (False, f"exit {Atual['exit']} != {Dado['exit']}")
        elif [X[:3] for X in Atual["lista"]] != [X[:3] for X in Dado["lista"]]:
            Medida[Chav] = (False, "lista (codigo, arquivo, linha) diferente")
        else:
            Medida[Chav] = (True, "ok")
    print(f"medida em {PastaTemp}:{sum(1 for V in Medida.values() if V[0])} ok de {len(Medida)}")
    return Medida


def AjustarColunas(Fixture, Lista):
    """Troca so o numero de coluna de cada linha do .esperado.jsonl, casando pela ordem (codigo, arquivo, linha)."""
    Esp = Fixture.with_name(Fixture.stem + ".esperado.jsonl")
    if not Esp.exists():
        return 0
    Novas, Cursor, Trocas = [], 0, 0
    for Linha in Esp.read_bytes().decode("utf-8").splitlines(keepends=True):  # bytes: o fim de linha original se mantem
        if not Linha.strip():
            Novas.append(Linha)
            continue
        Esperado = json.loads(Linha)
        Chave3 = [Esperado.get("codigo"), Esperado.get("arquivo"), Esperado.get("linha")]
        while Cursor < len(Lista) and Lista[Cursor][:3] != Chave3:
            Cursor += 1
        if Cursor >= len(Lista):
            raise SystemExit(f"{Fixture.name}: esperado {Chave3} nao achado no check (nada gravado)")
        Coluna = Lista[Cursor][3]
        Cursor += 1
        if Esperado.get("coluna") != Coluna:
            Trocas += 1
        Novas.append(re.sub(r'"coluna": \d+', f'"coluna": {Coluna}', Linha, count=1))
    Esp.write_bytes("".join(Novas).encode("utf-8"))
    return Trocas


def Aplicar(Base):
    Medida = Medir(Base)
    Aprovados = [C for C, (Ok, _) in Medida.items() if Ok]
    Migrar([RAIZ / "tests" / C for C in Aprovados])
    TrocasTotal = 0
    for Chav in Aprovados:
        Caminho = RAIZ / "tests" / Chav
        Atual = Check(Caminho)
        Dado = Base["arquivos"][Chav]
        if Atual["exit"] != Dado["exit"] or [X[:3] for X in Atual["lista"]] != [X[:3] for X in Dado["lista"]]:
            print(f"DIVERGE no lugar: {Chav} (nao ajustado)")
            continue
        TrocasTotal += AjustarColunas(Caminho, Atual["lista"])
    print(f"aplicados: {len(Aprovados)} | colunas trocadas nos .esperado: {TrocasTotal}")
    for Chav, (Ok, Motivo) in Medida.items():
        if not Ok:
            print(f"FICOU: {Chav} | {Motivo}")


def Conferir(Base):
    Chaves = list(Base["arquivos"])
    Atuais = ChecarTodos([RAIZ / "tests" / C for C in Chaves])
    Ruins = [C for C, A in zip(Chaves, Atuais)
             if A["exit"] != Base["arquivos"][C]["exit"]
             or [X[:3] for X in A["lista"]] != [X[:3] for X in Base["arquivos"][C]["lista"]]]
    print(f"conferir: {len(Chaves)} fixtures, {len(Ruins)} divergem da base (exit ou lista)")
    for C in Ruins:
        print("  DIVERGE:", C)


def Colunas(Pastas, Compilador):
    """F6/P4: ajusta so a coluna dos .esperado.jsonl das pastas dadas; o que mudar de (codigo, arquivo, linha) e relatado."""
    global FORJA
    FORJA = Compilador
    Trocas, Ruins = 0, []
    for Pasta in Pastas:
        for Fixture in sorted(Pasta.glob("err_*.fj")):
            Esp = Fixture.with_name(Fixture.stem + ".esperado.jsonl")
            if not Esp.exists() or not TemCabecalho(Fixture):
                continue
            try:
                Trocas += AjustarColunas(Fixture, Check(Fixture)["lista"])
            except SystemExit as Falha:
                Ruins.append(str(Falha))
    print(f"colunas trocadas: {Trocas} | sem casar: {len(Ruins)}")
    for Motivo in Ruins:
        print("  ", Motivo)


def Principal():
    Pa = argparse.ArgumentParser(description="F4 sintaxe v2: fixtures err_*.fj")
    Grupo = Pa.add_mutually_exclusive_group(required=True)
    Grupo.add_argument("--gravar-base", type=Path)
    Grupo.add_argument("--medir", type=Path)
    Grupo.add_argument("--aplicar", type=Path)
    Grupo.add_argument("--conferir", type=Path)
    Grupo.add_argument("--colunas", type=Path, nargs="+")
    Pa.add_argument("--forja", type=Path, default=FORJA)
    Arg = Pa.parse_args()
    if Arg.colunas:
        return Colunas(Arg.colunas, Arg.forja)
    if Arg.gravar_base:
        return GravarBase(Arg.gravar_base)
    Base = json.loads((Arg.medir or Arg.aplicar or Arg.conferir).read_text(encoding="utf-8"))
    if Arg.medir:
        for Chav, (Ok, Motivo) in Medir(Base).items():
            if not Ok:
                print(f"NAO: {Chav} | {Motivo}")
    elif Arg.aplicar:
        Aplicar(Base)
    else:
        Conferir(Base)


if __name__ == "__main__":
    Principal()
