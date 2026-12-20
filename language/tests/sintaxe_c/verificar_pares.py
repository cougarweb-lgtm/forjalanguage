"""Verifica os pares de sintaxe C: lado atual (NN_tema.fj) x lado v2 (NN_tema.v2.fj).

Uso:
    python verificar_pares.py --forja <exe absoluto> [--so <trecho do nome>]

Para cada par, cada lado vai para uma pasta temporaria propria com o nome a.fj
(o id da arvore leva o nome do modulo). Compara `forja ast --no-pos a.fj` (identica)
e `forja run a.fj` (stdout e exit). Resultado por par:
    ok       os dois lados compilam, rodam e batem
    diverge  os dois lados rodam, mas a AST ou a saida diferem
    erro     um dos lados nao compila ou nao roda
Sai com 1 se algum par nao estiver ok.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PASTA_PARES = Path(__file__).resolve().parent / "pares"
PASTA_AUX = PASTA_PARES / "aux_v1"
SUFIXO_V2 = ".v2.fj"
PREFIXO_TEMP = "fj_prova_sintaxe_c_"
TIMEOUT_S = 120
TRECHO_ERRO = 160


def ListarPares(Pasta, Trecho):
    """Devolve (Pares, Faltando): Pares = (nome, lado atual, lado v2)."""
    Pares, Faltando = [], []
    for Atual in sorted(Pasta.glob("*.fj")):
        if Atual.name.endswith(SUFIXO_V2):
            continue
        Nome = Atual.stem
        if Trecho and Trecho not in Nome:
            continue
        LadoV2 = Pasta / (Nome + SUFIXO_V2)
        if LadoV2.exists():
            Pares.append((Nome, Atual, LadoV2))
        else:
            Faltando.append(Nome)
    return Pares, Faltando


def RodarForja(Forja, PastaLado, Argumentos):
    """Roda o forja por subprocess; devolve (rc, stdout bytes, stderr texto)."""
    try:
        Saida = subprocess.run(
            [Forja, *Argumentos],
            cwd=PastaLado,
            capture_output=True,
            timeout=TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        return -1, b"", f"tempo esgotado ({TIMEOUT_S} s)"
    return Saida.returncode, Saida.stdout, Saida.stderr.decode("utf-8", "replace")


def ConverterCopia(Forja, Pasta):
    """Os lados v1 (e os auxiliares) so existem como sintaxe antiga; o forja atual le so v2.
    Cada .fj vai para v2 SO na copia temporaria (o v2 ja escrito sai sem trocas). Uma falha
    de conversao aparece depois, como falha de `ast` do lado."""
    for Fonte in sorted(Pasta.rglob("*.fj")):
        RodarForja(Forja, Pasta, ["migrate", "--syntax", "v2", "--apply", Fonte.relative_to(Pasta).as_posix()])


def ExecutarLado(Forja, Fonte):
    """Copia o lado para uma pasta propria como a.fj, converte a copia para v2 e roda ast e run."""
    Pasta = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    try:
        shutil.copyfile(Fonte, Pasta / "a.fj")
        if PASTA_AUX.is_dir():
            shutil.copytree(PASTA_AUX, Pasta, dirs_exist_ok=True)
        ConverterCopia(Forja, Pasta)
        Ast = RodarForja(Forja, Pasta, ["ast", "--no-pos", "a.fj"])
        Run = None
        if Ast[0] == 0:
            Run = RodarForja(Forja, Pasta, ["run", "a.fj"])
        return {"ast": Ast, "run": Run}
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)


def TrechoDe(Rc, Saida, Erro):
    """Primeiros caracteres da saida de um comando que falhou."""
    Texto = (Saida.decode("utf-8", "replace") if isinstance(Saida, bytes) else Saida) or ""
    Texto = (Texto + " " + (Erro or "")).strip().replace("\n", " ")
    return f"rc={Rc} {Texto[:TRECHO_ERRO]}"


def AcharFalhaDeLado(Rotulo, Lado):
    """Devolve a descricao da falha de um lado, ou None se compila e roda."""
    Rc, Saida, Erro = Lado["ast"]
    if Rc != 0:
        return f"{Rotulo}: ast falhou, {TrechoDe(Rc, Saida, Erro)}"
    if Lado["run"] is None:
        return f"{Rotulo}: run nao executado"
    Rc, Saida, Erro = Lado["run"]
    if Rc != 0:
        return f"{Rotulo}: run falhou, {TrechoDe(Rc, Saida, Erro)}"
    return None


def CompararLados(Atual, LadoV2):
    """Compara os dois lados que ja rodaram; devolve (status, detalhe)."""
    Falha = AcharFalhaDeLado("atual", Atual) or AcharFalhaDeLado("v2", LadoV2)
    if Falha:
        return "erro", Falha
    Diferencas = []
    if Atual["ast"][1] != LadoV2["ast"][1]:
        Diferencas.append("ast diferente")
    if Atual["run"][1] != LadoV2["run"][1]:
        Diferencas.append("saida diferente")
    if Atual["run"][0] != LadoV2["run"][0]:
        Diferencas.append("exit diferente")
    if Diferencas:
        return "diverge", ", ".join(Diferencas)
    return "ok", ""


def Main():
    sys.stdout.reconfigure(encoding="utf-8")
    Parser = argparse.ArgumentParser(description="Verifica os pares de sintaxe C (atual x v2).")
    Parser.add_argument("--forja", required=True, help="caminho absoluto do forja.exe")
    Parser.add_argument("--so", default="", help="roda so os pares cujo nome contem este trecho")
    Args = Parser.parse_args()

    Forja = Path(Args.forja)
    if not Forja.is_absolute() or not Forja.is_file():
        print(f"--forja precisa ser caminho absoluto de um arquivo existente: {Args.forja}")
        return 2

    Pares, Faltando = ListarPares(PASTA_PARES, Args.so)
    for Nome in Faltando:
        print(f"{Nome}: erro (falta o lado v2 {Nome}{SUFIXO_V2})")
    if not Pares and not Faltando:
        print("nenhum par encontrado")
        return 2

    Contagem = {"ok": 0, "diverge": 0, "erro": len(Faltando)}
    AtuaisRodam = 0
    for Nome, ArqAtual, ArqV2 in Pares:
        Atual = ExecutarLado(str(Forja), ArqAtual)
        LadoV2 = ExecutarLado(str(Forja), ArqV2)
        if AcharFalhaDeLado("atual", Atual) is None:
            AtuaisRodam += 1
        Status, Detalhe = CompararLados(Atual, LadoV2)
        Contagem[Status] += 1
        Linha = f"{Nome}: {Status}"
        if Detalhe:
            Linha += f" ({Detalhe})"
        print(Linha)

    Total = len(Pares) + len(Faltando)
    print(
        f"total: {Total} pares | ok {Contagem['ok']} | diverge {Contagem['diverge']} "
        f"| erro {Contagem['erro']} | lado atual roda: {AtuaisRodam}/{len(Pares)}"
    )
    return 0 if Contagem["ok"] == Total else 1


if __name__ == "__main__":
    sys.exit(Main())
