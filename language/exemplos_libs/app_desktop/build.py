# build.py 0.3.0 - builds ForjaTodoExample.exe with the Forja compiler, icon app.ico (--icon), and turns the console subsystem off (GUI), so no black window opens.
# Also writes a standalone page (--pagina) for a plain browser: the same ui\ files with the CSS and the scripts inlined, no bridge (the page then uses its in-memory stand-in).
# Run: python build.py [--dev] [--forja forja.exe]        -> build\ForjaTodoExample.exe
#      python build.py --pagina <arquivo.html>            -> standalone page for a browser (no compiler needed)
# Depends on: the `forja` compiler (default: forja on PATH) only for the exe; the optional tool PE_SUBSISTEMA (env var, path of pe_subsistema.py) is used when set, else SetSubsystemGui does the same in pure Python.
# Changelog: 0.3.0 (15/12/2026) --icon app.ico on the forja build (needs Forja 0.50.0 or newer). 0.2.0 (15/12/2026) MontarPaginaUnica for browser preview. 0.1.0 (15/12/2026) creation.
import argparse
import os
import shutil
import struct
import subprocess
import sys

PastaDoScript = os.path.dirname(os.path.abspath(__file__))
NomeExe = "ForjaTodoExample.exe"
PastaSaida = os.path.join(PastaDoScript, "build")
PastaUi = os.path.join(PastaDoScript, "ui")
FerramentaPe = os.environ.get("PE_SUBSISTEMA", "")  # optional: path of an external pe_subsistema.py
SubsistemaGui = 2


def SetSubsystemGui(CaminhoExe):
    # PE header: e_lfanew at offset 0x3C points to "PE\0\0"; the optional header starts 24 bytes later and Subsystem sits at +68.
    with open(CaminhoExe, "r+b") as Arquivo:
        Arquivo.seek(0x3C)
        (Lfanew,) = struct.unpack("<I", Arquivo.read(4))
        Arquivo.seek(Lfanew)
        if Arquivo.read(4) != b"PE\x00\x00":
            raise ValueError("not a PE file: " + CaminhoExe)
        Arquivo.seek(Lfanew + 24 + 68)
        Arquivo.write(struct.pack("<H", SubsistemaGui))


def TirarConsole(CaminhoExe):
    if FerramentaPe and os.path.exists(FerramentaPe):
        subprocess.run([sys.executable, FerramentaPe, CaminhoExe, "--gui"], check=True)
    else:
        SetSubsystemGui(CaminhoExe)


def Construir(Forja, Dev):
    os.makedirs(PastaSaida, exist_ok=True)
    CaminhoExe = os.path.join(PastaSaida, NomeExe)
    Comando = [Forja, "build"]
    if not Dev:
        Comando.append("--release")
    Comando += ["--icon", "app.ico", "app.fj", "-o", CaminhoExe]
    subprocess.run(Comando, cwd=PastaDoScript, check=True)
    TirarConsole(CaminhoExe)
    return CaminhoExe


def LerUi(Nome):
    with open(os.path.join(PastaUi, Nome), "r", encoding="utf-8") as Arquivo:
        return Arquivo.read()


def MontarPaginaUnica(CaminhoSaida):
    # Same replacements as core\window.fj montar_pagina, without the selftest script.
    Pagina = LerUi("index.html")
    Pagina = Pagina.replace("/*@BOOTSTRAP@*/", LerUi("bootstrap.min.css"))
    Pagina = Pagina.replace("/*@APP_CSS@*/", LerUi("app.css"))
    Pagina = Pagina.replace("/*@APP_JS@*/", LerUi("app.js"))
    Pagina = Pagina.replace("/*@SELFTEST@*/", "")
    with open(CaminhoSaida, "w", encoding="utf-8", newline="\n") as Arquivo:
        Arquivo.write(Pagina)
    return CaminhoSaida


def Principal():
    Analisador = argparse.ArgumentParser(description="Builds ForjaTodoExample.exe (GUI subsystem) or a standalone browser page.")
    Analisador.add_argument("--dev", action="store_true", help="development build (no --release)")
    Analisador.add_argument("--forja", default=shutil.which("forja") or "forja", help="path to forja.exe")
    Analisador.add_argument("--pagina", default="", help="write the standalone page to this file and stop")
    Argumentos = Analisador.parse_args()
    if Argumentos.pagina:
        print("ok " + MontarPaginaUnica(Argumentos.pagina))
        return 0
    CaminhoExe = Construir(Argumentos.forja, Argumentos.dev)
    print("ok " + CaminhoExe + " (" + str(os.path.getsize(CaminhoExe)) + " bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(Principal())
