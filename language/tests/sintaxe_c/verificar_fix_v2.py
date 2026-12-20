"""Verifica o `forja fix` em arquivo na sintaxe nova (v2) sobre os pares de fix_v2\\ (fatia E do plano F3a).

Uso:
    python verificar_fix_v2.py --forja <exe> [--so <trecho do nome>] [--gravar]

Cada par e fix_v2\\<Exxxx>_<tema>.antes.fj + .depois.fj. O antes e copiado para %TEMP%\\fj_prova_fix2_* (com
fix_v2\\aux_v1 ao lado, quando existe) e recebe `fix --apply --also-likely`. Confere:
    (a) o antes tem o codigo do nome no `check` (o caso e alcancavel na v2);
    (b) o resultado e o .depois byte a byte, e o fix saiu 0;
    (c) o `check` do resultado nao tem mais o codigo (RESTAM diz quantos sobram de proposito) nem outro erro;
    (d) o resultado continua v2 (marca no byte 0, uma so).
--gravar escreve os .depois a partir do resultado (revisar a mao antes de guardar).
Sai com 1 se algum par falha, 2 se nao ha pares.
Versao: 0.1.0
Changelog: 0.1.0 - primeira versao.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PASTA = Path(__file__).resolve().parent / "fix_v2"
MARCA = b"/* forja v2 */"
# diagnosticos que ficam de proposito: a outra forma da mesma linha nao tem troca mecanica; o new guardado pede o delete
RESTAM = {"E0110_duas_na_linha": ["E0110"], "E0310_guardar": ["E0317"]}


def Rodar(Forja, Argumentos, Cwd):
    Proc = subprocess.run([str(Forja), *Argumentos], cwd=str(Cwd), capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
    return Proc.returncode, Proc.stdout.decode("utf-8", "replace"), Proc.stderr.decode("utf-8", "replace")


def Codigos(Forja, Pasta):
    _, Saida, _ = Rodar(Forja, ["check", "a.fj"], Pasta)
    return [json.loads(Linha)["codigo"] for Linha in Saida.splitlines() if Linha.startswith("{")]


def Conferir(Forja, Antes, Raiz, Gravar):
    Nome = Antes.name[:-len(".antes.fj")]
    Codigo = Nome.split("_")[0]
    Pasta = Raiz / Nome
    Pasta.mkdir()
    if (PASTA / "aux_v1").is_dir():
        shutil.copytree(PASTA / "aux_v1", Pasta, dirs_exist_ok=True)
    Alvo = Pasta / "a.fj"
    shutil.copy2(Antes, Alvo)
    if Codigo not in Codigos(Forja, Pasta):
        return f"o antes nao da {Codigo}"
    Rc, Saida, Err = Rodar(Forja, ["fix", "a.fj", "--apply", "--also-likely"], Pasta)
    Novo = Alvo.read_bytes()
    Depois = PASTA / f"{Nome}.depois.fj"
    if Gravar:
        Depois.write_bytes(Novo)
    if Rc != 0:
        return f"fix rc={Rc}: {' '.join((Err or Saida).split())[:200]}"
    if not Depois.is_file() or Novo != Depois.read_bytes():
        return f"difere do esperado: {Novo.decode('utf-8', 'replace')!r}"
    Sobra = Codigos(Forja, Pasta)
    if Sobra != RESTAM.get(Nome, []):
        return f"check depois do fix: {Sobra}"
    if not Novo.startswith(MARCA) or Novo.count(MARCA) != 1:
        return "a marca v2 saiu do lugar"
    return ""


def Principal():
    Ap = argparse.ArgumentParser(description="forja fix em arquivo v2")
    Ap.add_argument("--forja", required=True)
    Ap.add_argument("--so", default="")
    Ap.add_argument("--gravar", action="store_true")
    A = Ap.parse_args()
    Forja = Path(A.forja).resolve()
    Pares = [Arq for Arq in sorted(PASTA.glob("*.antes.fj")) if A.so in Arq.name]
    if not Forja.is_file() or not Pares:
        print(f"nada a conferir (forja={Forja.is_file()}, pares={len(Pares)})")
        return 2
    Falhas = 0
    with tempfile.TemporaryDirectory(prefix="fj_prova_fix2_") as Raiz:
        for Antes in Pares:
            Motivo = Conferir(Forja, Antes, Path(Raiz), A.gravar)
            Falhas += 1 if Motivo else 0
            print(f"{'FALHA' if Motivo else 'ok':<6}{Antes.name[:-len('.antes.fj')]} {Motivo}")
    print(f"TOTAL pares={len(Pares)} ok={len(Pares) - Falhas} falhas={Falhas}")
    return 1 if Falhas else 0


if __name__ == "__main__":
    sys.exit(Principal())
