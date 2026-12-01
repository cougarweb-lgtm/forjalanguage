"""verificar_dll_threads.py - DLL Forja com threads proprias, chamada por threads do host (Windows x64).

Cada modo (dev e --release) compila dll_threads.fj numa pasta temporaria (`build --modo dll`), e um processo filho
carrega a DLL por ctypes e chama somar_ate de 2 threads Python ao mesmo tempo (8 threads Forja por chamada).
O pai confere o codigo de saida do filho, que o stderr esta vazio e que todas as chamadas deram 0..<LIMITE.

Uso: python -I verificar_dll_threads.py [--forja <forja.exe>] [--fixture <arq.fj>] [--vezes N]
     padrao: forja = language\\compiler\\forja.exe; fixture = dll_threads.fj ao lado; N = 200 chamadas por fio (400 por modo).
     Prova de que o teste reprova: copia da fixture com a soma errada passada em --fixture (deve dar exit 1).
Saida: uma linha por modo e "RESULTADO: tudo certo (N/N chamadas, stderr vazio, dev e release)" ou "RESULTADO: FALHOU" + FALHA por modo; exit 0 so sem falha.
Versao: 0.1.0
Changelog: 0.1.0 - 01/12/2026: primeira versao (capacidade DLL com threads, provada na 0.48.3; fio Python por ctypes, stderr conferido no filho).
Verificacao: python -I verificar_dll_threads.py --forja <forja.exe>
"""
import argparse
import ctypes
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

PastaAqui = pathlib.Path(__file__).resolve().parent
ForjaPadrao = PastaAqui.parents[3] / "compiler" / "forja.exe"
FixturePadrao = PastaAqui / "dll_threads.fj"
LIMITE = 100000
THREADS_FORJA = 8
FIOS_PYTHON = 2
VEZES_PADRAO = 200
MODOS = [("dev", []), ("release", ["--release"])]
PadraoContagem = re.compile(r"chamadas certas: (\d+)/(\d+)")


def ConstruirDll(Forja, Fixture, Nome, Opcoes, Pasta):
    """build --modo dll da fixture; devolve (caminho da DLL, None) ou (None, motivo)."""
    Dll = Pasta / f"dll_threads_{Nome}.dll"
    Cmd = [str(Forja), "build", "--modo", "dll", *Opcoes, str(Fixture), "-o", str(Dll)]
    Rodada = subprocess.run(Cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    if Rodada.returncode != 0:
        return None, f"build rc={Rodada.returncode}: {Rodada.stdout.strip()[:200]} {Rodada.stderr.strip()[:200]}"
    if not Dll.exists():
        return None, "build nao gerou a DLL"
    return Dll, None


def ChamarDoFio(Dll, Vezes, Resultados):
    """Um fio Python: Vezes chamadas de somar_ate; cada resultado vai para a lista (a lista e atomica no CPython)."""
    for _ in range(Vezes):
        Resultados.append(Dll.somar_ate(LIMITE, THREADS_FORJA))


def Filho(CaminhoDll, Vezes):
    """Modo --filho: roda dentro do processo filho, que o pai confere (exit e stderr)."""
    Dll = ctypes.CDLL(CaminhoDll)
    Dll.somar_ate.argtypes = [ctypes.c_uint64, ctypes.c_uint32]
    Dll.somar_ate.restype = ctypes.c_int64
    Esperado = sum(range(LIMITE))
    Resultados = []
    Fios = [threading.Thread(target=ChamarDoFio, args=(Dll, Vezes, Resultados)) for _ in range(FIOS_PYTHON)]
    for Fio in Fios:
        Fio.start()
    for Fio in Fios:
        Fio.join()
    Certas = sum(1 for Obtido in Resultados if Obtido == Esperado)
    Erradas = [Obtido for Obtido in Resultados if Obtido != Esperado][:3]
    print(f"chamadas certas: {Certas}/{FIOS_PYTHON * Vezes}; erros: {Erradas}")
    return 0 if Certas == FIOS_PYTHON * Vezes else 1


def RodarModo(Forja, Fixture, Nome, Opcoes, Vezes, Pasta):
    """Constroi e roda um modo; devolve (chamadas certas, chamadas totais, lista de falhas)."""
    Dll, Motivo = ConstruirDll(Forja, Fixture, Nome, Opcoes, Pasta)
    if Dll is None:
        return 0, FIOS_PYTHON * Vezes, [f"{Nome}: {Motivo}"]
    Cmd = [sys.executable, "-I", str(pathlib.Path(__file__).resolve()), "--filho", str(Dll), "--vezes", str(Vezes)]
    Rodada = subprocess.run(Cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    Falhas = []
    Casamento = PadraoContagem.search(Rodada.stdout)
    Certas, Totais = (int(Casamento.group(1)), int(Casamento.group(2))) if Casamento else (0, FIOS_PYTHON * Vezes)
    if Rodada.returncode != 0:
        Falhas.append(f"{Nome}: filho rc={Rodada.returncode}: {Rodada.stdout.strip()[:200]}")
    if Rodada.stderr.strip():
        Falhas.append(f"{Nome}: stderr nao vazio: {Rodada.stderr.strip()[:200]!r}")
    return Certas, Totais, Falhas


def Principal(Argv):
    Analisador = argparse.ArgumentParser(description="DLL Forja com threads, chamada por threads do host.")
    Analisador.add_argument("--forja", default=str(ForjaPadrao))
    Analisador.add_argument("--fixture", default=str(FixturePadrao))
    Analisador.add_argument("--vezes", type=int, default=VEZES_PADRAO)
    Analisador.add_argument("--filho", default=None, help="interno: roda as chamadas numa DLL ja construida")
    Opcoes = Analisador.parse_args(Argv)
    if Opcoes.filho:
        return Filho(Opcoes.filho, Opcoes.vezes)
    Pasta = pathlib.Path(tempfile.mkdtemp(prefix="forja_dll_threads_"))
    Falhas = []
    Certas = Totais = 0
    try:
        for Nome, Flags in MODOS:
            C, T, Erros = RodarModo(Opcoes.forja, Opcoes.fixture, Nome, Flags, Opcoes.vezes, Pasta)
            Certas += C
            Totais += T
            Falhas.extend(Erros)
            print(f"modo {Nome}: {C}/{T} chamadas")
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    for Falha in Falhas:
        print("FALHA", Falha)
    if Falhas:
        print(f"RESULTADO: FALHOU ({Certas}/{Totais} chamadas)")
        return 1
    print(f"RESULTADO: tudo certo ({Certas}/{Totais} chamadas, stderr vazio, dev e release)")
    return 0


if __name__ == "__main__":
    sys.exit(Principal(sys.argv[1:]))
