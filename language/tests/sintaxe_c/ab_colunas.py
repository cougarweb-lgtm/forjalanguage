"""Prova AB das colunas: hash sem versao e tamanho dos builds --release.

Itens:
  - fontes do bytes_x64 (01-04 de examples + tests\\nativo\\m1\\*.fj) nos 2 alvos x64;
  - examples 01_hello, 04_defer_and_tests e 06_map_word_count nos 5 alvos nao-Windows
    (aarch64-linux, aarch64-linux-android, aarch64-apple-ios, aarch64-apple-ios-sim, wasm32-wasip1).

Para cada item grava duas medidas: hash (sem os bytes de versao, via mascara_versao) de
`build --release --checagem nao` e tamanho de `build --release` padrao.

  --forja <exe>             compilador usado
  --raiz <pasta>            pasta language a compilar (examples fica em <raiz>\\..\\examples)
  --gravar <base.json>      grava a linha de base
  --conferir <base.json>    recompila e lista cada diferenca (hash ou tamanho); sai 1 se houver

Saida de --conferir: `ab_colunas: N/N iguais`; exit 0 so com 0 diferencas.
Versao 0.1.0 (20/12/2026) - prova AB da coluna v2.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "nativo" / "otim"))
import mascara_versao as Mascara  # noqa: E402

EXEMPLOS_A64 = ["01_hello.fj", "02_result.fj", "03_units_and_range.fj", "04_defer_and_tests.fj"]
ALVOS_A64 = ["x86_64-windows", "x86_64-linux"]
EXEMPLOS_EXTRAS = ["01_hello.fj", "04_defer_and_tests.fj", "06_map_word_count.fj"]
ALVOS_EXTRAS = ["aarch64-linux", "aarch64-linux-android", "aarch64-apple-ios", "aarch64-apple-ios-sim", "wasm32-wasip1"]
ARGS_HASH = ["--release", "--checagem", "nao"]
ARGS_TAMANHO = ["--release"]
TIMEOUT_BUILD = 300


def ListarItens(Raiz: Path) -> list:
    """(nome, caminho, alvo) de cada item: fontes da A64 nos alvos x64 e exemplos extras nos alvos nao-Windows."""
    Exemplos = Raiz.parent / "examples"
    Fontes = [(Nome, Exemplos / Nome) for Nome in EXEMPLOS_A64]
    Fontes += [("m1/" + Caminho.name, Caminho) for Caminho in sorted((Raiz / "tests" / "nativo" / "m1").glob("*.fj"))]
    Itens = [(Nome, Caminho, Alvo) for Nome, Caminho in Fontes for Alvo in ALVOS_A64]
    Itens += [(Nome, Exemplos / Nome, Alvo) for Nome in EXEMPLOS_EXTRAS for Alvo in ALVOS_EXTRAS]
    return Itens


def Construir(Forja: Path, Fonte: Path, Alvo: str, Argumentos: list, Saida: Path) -> str:
    """'' se `forja build` gerou a saida; senao 'FALHA rc=N' (o rc do compilador)."""
    Comando = [str(Forja), "build", "--target", Alvo, *Argumentos, str(Fonte), "-o", str(Saida)]
    Processo = subprocess.run(Comando, capture_output=True, text=True, timeout=TIMEOUT_BUILD, stdin=subprocess.DEVNULL)
    if Processo.returncode != 0 or not Saida.is_file():
        return f"FALHA rc={Processo.returncode}"
    return ""


def MedirItem(Forja: Path, Versoes: tuple, Rotulo: str, Item: tuple, Pasta: Path) -> dict:
    """{'nome|alvo|hash': sha ou FALHA, 'nome|alvo|tamanho': bytes ou FALHA} de um item."""
    Nome, Fonte, Alvo = Item
    Chave = f"{Nome}|{Alvo}"
    Hash = Pasta / f"{Rotulo}_hash.bin"
    Falha = Construir(Forja, Fonte, Alvo, ARGS_HASH, Hash)
    Medidas = {f"{Chave}|hash": Falha or Mascara.HashSemVersao(Hash, Versoes)}
    Tamanho = Pasta / f"{Rotulo}_tamanho.bin"
    Falha = Construir(Forja, Fonte, Alvo, ARGS_TAMANHO, Tamanho)
    Medidas[f"{Chave}|tamanho"] = Falha or str(os.path.getsize(Tamanho))
    return Medidas


def ColetarMedidas(Forja: Path, Raiz: Path) -> dict:
    """Medidas de todos os itens. Builds em sequencia: o compilador grava cache e nao deve rodar em paralelo."""
    Itens = ListarItens(Raiz)
    Versoes = Mascara.VersoesDoForja(Forja)
    Pasta = Path(tempfile.gettempdir()) / "fj_ab_colunas"
    shutil.rmtree(Pasta, ignore_errors=True)
    Pasta.mkdir(parents=True, exist_ok=True)
    try:
        Medidas = {}
        for Indice, Item in enumerate(Itens):
            Medidas.update(MedirItem(Forja, Versoes, f"i{Indice}", Item, Pasta))
        if len(Medidas) != 2 * len(Itens):
            raise RuntimeError(f"chaves repetidas: {len(Itens)} itens geraram {len(Medidas)} medidas")
        return Medidas
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)


def Conferir(Base: dict, Atual: dict) -> int:
    """Lista cada chave diferente entre a base e a medida atual; 0 so sem diferenca."""
    Diferentes = [Chave for Chave in sorted(set(Base) | set(Atual)) if Atual.get(Chave) != Base.get(Chave)]
    for Chave in Diferentes:
        Tipo = Chave.rsplit("|", 1)[1]
        print(f"DIVERGE {Tipo} {Chave}: base={Base.get(Chave)} atual={Atual.get(Chave)}")
    Iguais = len(Base) - len([Chave for Chave in Diferentes if Chave in Base])
    print(f"ab_colunas: {Iguais}/{len(Base)} iguais")
    return 0 if not Diferentes else 1


def Main() -> int:
    Parser = argparse.ArgumentParser(description="Prova AB das colunas: hash e tamanho dos builds --release.")
    Grupo = Parser.add_mutually_exclusive_group(required=True)
    Grupo.add_argument("--gravar", metavar="base.json")
    Grupo.add_argument("--conferir", metavar="base.json")
    Parser.add_argument("--forja", required=True)
    Parser.add_argument("--raiz", required=True)
    Args = Parser.parse_args()
    Forja = Path(Args.forja).resolve()
    Raiz = Path(Args.raiz).resolve()
    Atual = ColetarMedidas(Forja, Raiz)
    if Args.gravar:
        Destino = Path(Args.gravar).resolve()
        Destino.write_text(json.dumps(Atual, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"ab_colunas: gravados {len(Atual)} valores em {Destino} (forja {Forja}, raiz {Raiz})")
        return 0
    Base = json.loads(Path(Args.conferir).read_text(encoding="utf-8"))
    return Conferir(Base, Atual)


if __name__ == "__main__":
    sys.exit(Main())
