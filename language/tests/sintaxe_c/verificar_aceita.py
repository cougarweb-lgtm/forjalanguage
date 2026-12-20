"""Verifica a sintaxe v2 que deve ser ACEITA: aceita\\*.v2.fj.

Uso:
    python verificar_aceita.py --forja <exe absoluto> [--so <trecho do nome>]

Para cada arquivo: `forja check` sai com 0 (sem saida), `forja ast --no-pos` sai com 0 e,
quando existe o par v1 `NN_tema.fj` ao lado, a AST e identica a dele. Cada lado vai para uma
pasta temporaria propria como a.fj (o id da arvore leva o nome do modulo).
Pasta temporaria comeca com fj_prova_. Sai com 1 se algum arquivo nao estiver ok.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PASTA_ACEITA = Path(__file__).resolve().parent / "aceita"
PASTA_AUX = Path(__file__).resolve().parent / "pares" / "aux_v1"
SUFIXO_V2 = ".v2.fj"
PREFIXO_TEMP = "fj_prova_sintaxe_c_aceita_"
TIMEOUT_S = 120
TRECHO_ERRO = 200


def RodarForja(Forja, Pasta, Argumentos):
    """Roda o forja por subprocess; devolve (rc, stdout bytes, stderr texto)."""
    try:
        Saida = subprocess.run([Forja, *Argumentos], cwd=Pasta, capture_output=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return -1, b"", f"tempo esgotado ({TIMEOUT_S} s)"
    return Saida.returncode, Saida.stdout, Saida.stderr.decode("utf-8", "replace")


def ChecarEAst(Forja, Fonte):
    """Copia o fonte para a.fj numa pasta propria e roda check e ast."""
    Pasta = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    try:
        shutil.copyfile(Fonte, Pasta / "a.fj")
        if PASTA_AUX.is_dir():
            shutil.copytree(PASTA_AUX, Pasta, dirs_exist_ok=True)
        Check = RodarForja(Forja, Pasta, ["check", "a.fj"])
        Ast = None
        if Check[0] == 0:
            Ast = RodarForja(Forja, Pasta, ["ast", "--no-pos", "a.fj"])
        return {"check": Check, "ast": Ast}
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)


def TrechoDe(Rc, Saida, Erro):
    """Primeiros caracteres de uma saida que falhou."""
    Texto = (Saida.decode("utf-8", "replace") if isinstance(Saida, bytes) else Saida) or ""
    Texto = (Texto + " " + (Erro or "")).strip().replace("\n", " ")
    return f"rc={Rc} {Texto[:TRECHO_ERRO]}"


def AvaliarLado(Lado):
    """Devolve a falha do lado (check ou ast), ou None se esta ok."""
    Rc, Saida, Erro = Lado["check"]
    if Rc != 0:
        return f"check falhou, {TrechoDe(Rc, Saida, Erro)}"
    if Lado["ast"] is None:
        return "ast nao executado"
    Rc, Saida, Erro = Lado["ast"]
    if Rc != 0:
        return f"ast falhou, {TrechoDe(Rc, Saida, Erro)}"
    return None


def ListarAceitos(Trecho):
    return [A for A in sorted(PASTA_ACEITA.glob("*" + SUFIXO_V2)) if not Trecho or Trecho in A.name]


def Main():
    sys.stdout.reconfigure(encoding="utf-8")
    Parser = argparse.ArgumentParser(description="Verifica a sintaxe v2 aceita (check, ast e par v1).")
    Parser.add_argument("--forja", required=True, help="caminho absoluto do forja.exe")
    Parser.add_argument("--so", default="", help="roda so os arquivos cujo nome contem este trecho")
    Args = Parser.parse_args()
    Forja = str(Path(Args.forja))

    Falhas = []
    Aceitos = ListarAceitos(Args.so)
    for Arquivo in Aceitos:
        Nome = Arquivo.name[: -len(SUFIXO_V2)]
        Lado = ChecarEAst(Forja, Arquivo)
        Falha = AvaliarLado(Lado)
        Par = PASTA_ACEITA / (Nome + ".fj")
        if Falha is None and Par.exists():
            Pasta = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
            try:
                shutil.copyfile(Par, Pasta / "a.fj")
                if PASTA_AUX.is_dir():
                    shutil.copytree(PASTA_AUX, Pasta, dirs_exist_ok=True)
                AstPar = RodarForja(Forja, Pasta, ["ast", "--no-pos", "a.fj"])
            finally:
                shutil.rmtree(Pasta, ignore_errors=True)
            if AstPar[0] != 0:
                Falha = f"par v1 nao compila, {TrechoDe(*AstPar)}"
            elif AstPar[1] != Lado["ast"][1]:
                Falha = "ast diferente do par v1"
        if Falha:
            Falhas.append(f"aceita/{Arquivo.name}: {Falha}")

    print(f"aceita    passou {len(Aceitos) - len(Falhas)}  falhou {len(Falhas)}")
    for Linha in Falhas:
        print("  " + Linha)
    return 1 if Falhas else 0


if __name__ == "__main__":
    sys.exit(Main())
