"""F3a: fins e inicios de no do `forja ast` em arquivo v2.

Versao: 0.1.0
Uso: python verificar_fins_v2.py --forja <exe absoluto> [--so TRECHO]

Para cada fonte ok_*.fj (as pastas do verificar_ast.py) roda `forja ast` COM posicoes no original v1 e numa copia
convertida por `forja migrate --syntax v2 --apply`, em dois modos (tudo: a pasta inteira; misto: so o topo da pasta,
os modulos das subpastas ficam v1), com e sem `--projeto`. Confere, no a no:
  - mesma arvore sem posicoes;
  - mesmas linhas de inicio e de fim;
  - recorte v2 sem cortar token, com parenteses balanceados;
  - declaracao e comando v2 terminando em '}' ou ';';
  - filho dentro do pai.
Sai com 1 se alguma falha.
"""
import argparse
import os
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ast"))

from verificar_ast import (PASTAS_OK, ErrosDePosicao, ItensDeRecorte, JsonDe, Recortar, Rodar, SemPosicoes)  # noqa: E402
import subprocess  # noqa: E402

MARCA = b"/* forja v2 */"
PREFIXO_TEMP = "fj_prova_f3a_"
MODOS = ("tudo", "misto")
PARALELO = 8
MAX_FALHAS = 25
FINAIS_DE_COMANDO = (b"}", b";")


def RodarEm(Forja, Pasta, Argumentos):
    return subprocess.run([str(Forja), *Argumentos], cwd=Pasta, capture_output=True, timeout=180, stdin=subprocess.DEVNULL)


def Ast(Forja, Pasta, Nome, Projeto):
    Extra = ["--projeto"] if Projeto else []
    Proc = RodarEm(Forja, Pasta, ["ast", *Extra, Nome])
    return JsonDe(Proc.stdout) if Proc.returncode == 0 else None


def Converter(Forja, Pasta, Recursivo):
    Arquivos = sorted(Pasta.rglob("*.fj") if Recursivo else Pasta.glob("*.fj"))
    with ThreadPoolExecutor(PARALELO) as Pool:
        list(Pool.map(lambda A: RodarEm(Forja, A.parent, ["migrate", "--syntax", "v2", "--apply", A.name]), Arquivos))


def NosComPosicao(Valor, Saida):
    """Todo objeto com pos e fim, na ordem do documento."""
    if isinstance(Valor, list):
        for Item in Valor:
            NosComPosicao(Item, Saida)
    elif isinstance(Valor, dict):
        if "pos" in Valor and "fim" in Valor:
            Saida.append(Valor)
        for Item in Valor.values():
            NosComPosicao(Item, Saida)
    return Saida


def EhPalavra(Byte):
    return Byte.isalnum() or Byte == b"_"


def Saldo(Texto):
    """Saldo de ()[]{} fora de texto, caractere e comentario."""
    Total, Pos, Aspas = 0, 0, None
    while Pos < len(Texto):
        Atual = Texto[Pos:Pos + 1]
        if Aspas:
            if Atual == b"\\":
                Pos += 1
            elif Atual == Aspas:
                Aspas = None
        elif Atual in (b'"', b"'"):
            Aspas = Atual
        elif Texto[Pos:Pos + 2] == b"//":
            Fim = Texto.find(b"\n", Pos)
            Pos = len(Texto) if Fim < 0 else Fim
        elif Texto[Pos:Pos + 2] == b"/*":
            Fim = Texto.find(b"*/", Pos + 2)
            Pos = len(Texto) if Fim < 0 else Fim + 1
        elif Atual in (b"(", b"[", b"{"):
            Total += 1
        elif Atual in (b")", b"]", b"}"):
            Total -= 1
        Pos += 1
    return Total


def CortaToken(Linhas, No):
    (L1, C1), (L2, C2) = No["pos"], No["fim"]
    Ini, Fim = Linhas[L1 - 1], Linhas[L2 - 1]
    NoInicio = EhPalavra(Ini[C1 - 2:C1 - 1]) and EhPalavra(Ini[C1 - 1:C1]) if C1 > 1 else False
    NoFim = EhPalavra(Fim[C2 - 2:C2 - 1]) and EhPalavra(Fim[C2 - 1:C2]) if C2 > 1 else False
    return NoInicio or NoFim


def ArquivoDoNo(Doc, Pasta, Nome):
    """(modulo, decls, linhas da fonte convertida) por modulo; o modulo de pasta usa o 'arquivo' de cada declaracao."""
    Modulos = Doc.get("modulos", [Doc])
    for Modulo in Modulos:
        for Decl in Modulo["declaracoes"]:
            Caminho = Decl.get("arquivo") or Modulo.get("arquivo") or Nome
            if Caminho.startswith("std:"):  # std embutida no compilador (varios .fj colados): nunca convertida, so linhas
                yield Decl, None
                continue
            yield Decl, Path(Caminho) if os.path.isabs(Caminho) else Pasta / Caminho


def JulgarRecortes(Doc1, Doc2, Pasta1, Pasta2, Nome):
    Falhas, Cache = [], {}
    for (Decl1, Arq1), (Decl2, Arq2) in zip(ArquivoDoNo(Doc1, Pasta1, Nome), ArquivoDoNo(Doc2, Pasta2, Nome)):
        if Arq2 is None:
            Linhas1 = [(N["pos"][0], N["fim"][0]) for N in NosComPosicao(Decl1, [])]
            if Linhas1 != [(N["pos"][0], N["fim"][0]) for N in NosComPosicao(Decl2, [])]:
                Falhas.append(f"{Decl2['id']}: linhas da std mudaram")
            continue
        for Arquivo in (Arq1, Arq2):
            if Arquivo not in Cache:
                Cache[Arquivo] = Arquivo.read_bytes().split(b"\n") if Arquivo.is_file() else None
        L1, L2 = Cache[Arq1], Cache[Arq2]
        if L1 is None or L2 is None:
            Falhas.append(f"{Decl2['id']}: arquivo da declaracao nao achado ({Arq2})")
            continue
        for No1, No2 in zip(NosComPosicao(Decl1, []), NosComPosicao(Decl2, [])):
            Rotulo = No2.get("id") or No2.get("nome") or No2.get("no")
            if (No1["pos"][0], No1["fim"][0]) != (No2["pos"][0], No2["fim"][0]):
                Falhas.append(f"{Rotulo}: linhas {No1['pos'][0]}-{No1['fim'][0]} viraram {No2['pos'][0]}-{No2['fim'][0]}")
                continue
            if No1["fim"][0] > len(L1) or No2["fim"][0] > len(L2):
                Falhas.append(f"{Rotulo}: linha {No2['fim'][0]} fora do arquivo {Arq2}")
                continue
            Texto1, Texto2 = Recortar(L1, No1["pos"], No1["fim"]), Recortar(L2, No2["pos"], No2["fim"])
            if not Texto1:  # o no nao tem extensao nem no v1 (membro extra de 'case A, B:')
                Falhas += [f"{Rotulo}: recorte so na v2 {Texto2[:60]!r}"] if Texto2 else []
            elif not Texto2 or Texto2 != Texto2.strip() or CortaToken(L2, No2):
                Falhas.append(f"{Rotulo}: recorte desalinhado {Texto2[:60]!r} (v1 {Texto1[:60]!r})")
            elif Saldo(Texto2) != 0 and Saldo(Texto1) == 0:
                Falhas.append(f"{Rotulo}: recorte desbalanceado {Texto2[:60]!r} (v1 {Texto1[:60]!r})")
        for Tipo, No in ItensDeRecorte({"declaracoes": [Decl2]}):
            if Tipo == "expr" or not L2[0].startswith(MARCA):  # modulo que ficou v1 (std, misto)
                continue
            if No["fim"][0] > len(L2):
                Falhas.append(f"{No['id']}: linha {No['fim'][0]} fora do arquivo {Arq2}")
                continue
            Texto = Recortar(L2, No["pos"], No["fim"])
            if not Texto.endswith(FINAIS_DE_COMANDO):
                Falhas.append(f"{No['id']}: {Tipo} nao termina em }} nem ; : {Texto[-60:]!r}")
    return Falhas


def JulgarArquivo(Forja, Original, Convertida, Nome, Modo):
    Falhas, Comparados = [], 0
    for Projeto in (False, True):
        Doc1 = Ast(Forja, Original, Nome, Projeto)
        if Doc1 is None:
            continue
        Doc2 = Ast(Forja, Convertida, Nome, Projeto)
        Rotulo = f"{Modo}{' --projeto' if Projeto else ''}"
        if Doc2 is None:
            Falhas.append(f"[{Rotulo}] ast do convertido falhou")
            continue
        Sem1, Sem2 = SemPosicoes(Doc1), SemPosicoes(Doc2)
        if Sem1 != Sem2:
            Falhas.append(f"[{Rotulo}] arvore sem posicoes difere")
            continue
        Comparados += 1
        Novas = [] if ErrosDePosicao(Doc1) else ErrosDePosicao(Doc2)
        Falhas += [f"[{Rotulo}] {F}" for F in Novas + JulgarRecortes(Doc1, Doc2, Original, Convertida, Nome)]
    return Falhas, Comparados


def Copiar(Origem, Destino):
    """copytree sem as pastas 'migrado' (juncao vendor que pode estar quebrada) e .claude."""
    shutil.copytree(Origem, Destino, ignore=shutil.ignore_patterns("migrado", ".claude", "__pycache__"))


def Principal():
    Ap = argparse.ArgumentParser(description="F3a: fins de no do forja ast em v2.")
    Ap.add_argument("--forja", required=True)
    Ap.add_argument("--so", default="")
    Args = Ap.parse_args()
    Forja = Path(Args.forja)
    if not Forja.is_absolute() or not Forja.is_file():
        print("--forja precisa ser o caminho absoluto de um exe existente")
        return 2
    Raiz = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    Falhas, Total, Comparados, Convertidos = [], 0, 0, 0
    try:
        for Indice, (Pasta, Padrao) in enumerate(PASTAS_OK):
            Nomes = [A.name for A in sorted(Pasta.glob(Padrao)) if Args.so in A.name]
            if not Nomes:
                continue
            Original = Raiz / f"{Indice}_v1"
            Copiar(Pasta, Original)
            for Modo in MODOS:
                Convertida = Raiz / f"{Indice}_{Modo}"
                Copiar(Pasta, Convertida)
                Converter(Forja, Convertida, Modo == "tudo")
                Alvos = [N for N in Nomes if (Convertida / N).read_bytes().startswith(MARCA)]
                with ThreadPoolExecutor(PARALELO) as Pool:
                    Res = list(Pool.map(lambda N: (N, JulgarArquivo(Forja, Original, Convertida, N, Modo)), Alvos))
                Total += len(Nomes)
                Convertidos += len(Alvos)
                for Nome, (Ruins, Feitos) in Res:
                    Comparados += Feitos
                    Falhas += [(f"{Pasta.name}/{Nome}", F) for F in Ruins]
    finally:
        shutil.rmtree(Raiz, ignore_errors=True)
    Arquivos = sorted({A for A, _ in Falhas})
    print(f"fontes x modos: {Total}  convertidas: {Convertidos}  documentos comparados: {Comparados}")
    print(f"falhas: {len(Falhas)} em {len(Arquivos)} arquivos")
    Vistos = set()
    for Arquivo, Linha in Falhas:
        if Arquivo not in Vistos and len(Vistos) < MAX_FALHAS:
            Vistos.add(Arquivo)
            print(f"    {Arquivo}: {Linha}")
    return 1 if Falhas or not Comparados else 0


if __name__ == "__main__":
    sys.exit(Principal())
