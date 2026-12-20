# construir_rt.py - gera os objetos do runtime nativo (rt_*.o) que o forja_fj embute por #load.
# Versao: 1.0.2
# Changelog: 1.0.2 - grafia do caminho do fonte por arquivo (CaminhoFonte): rt_win.c e rt_linux.c com barra normal, os demais com barra invertida; o __FILE__ entra no .o e os guardados seguem essa mistura (1.0.1 deu 6 diferencas, 1.0.0 deu 6 diferencas de barra).
#                    1.0.0 - F6 (20/12/2026): receita dos rt_*.o e do fadec_envelope.o tirada de compiler\construir.bat
#                    (0.60.0), sem a parte do compilador C. Mesmas flags, mesma ordem de objcopy; fonte do
#                    fadec_envelope movida para third\fadec_envelope\. Saida padrao = compiler\ (cwd do gcc).
# Depende de: gcc (>= 16 ou menos; -fdisable-tree-widening_mul so com gcc >= 16), objcopy (binutils).
# Uso: python -I construir_rt.py [--saida PASTA]   (--saida: outra pasta para comparar byte a byte)
# Verificacao: python -I construir_rt.py --saida <pasta temporaria> e comparar sha256 com compiler\rt_*.o
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ_LANGUAGE = Path(__file__).resolve().parents[2]
PASTA_COMPILER = RAIZ_LANGUAGE / "compiler"

OBJCOPY_BSS = [
    "--rename-section", ".data$rt_testes=.bss$rt_testes,alloc",
    "--rename-section", ".data$rt_stdout=.bss$rt_stdout,alloc",
    "--rename-section", ".data$rt_g_faixas=.bss$rt_g_faixas,alloc",
]
OBJETOS_WIN_BSS = ["rt_win_dev.o", "rt_win_rel.o", "rt_win_dev_crt.o", "rt_win_rel_crt.o"]
OBJETOS_LINUX_BSS_STRIP = ["rt_linux_dev.o", "rt_linux_rel.o", "rt_linux_comum.o", "rt_linux_es.o"]
OBJETOS_LINUX_RENOME = OBJETOS_LINUX_BSS_STRIP + ["rt_linux_entrada_cru.o", "rt_linux_entrada_libc.o"]
ARQ_RENOME_MEM = "renomear_mem_linux.txt"
FADEC_FONTE = "../third/fadec_envelope/fadec_envelope.c"
FADEC_SAIDA = "fadec_envelope.o"


def GccSemWidening():
    """gcc >= 16: -fdisable-tree-widening_mul (o .bat fazia o mesmo via gcc -dumpfullversion)."""
    Versao = subprocess.run(["gcc", "-dumpfullversion"], capture_output=True, text=True).stdout.strip()
    Maior = int(Versao.split(".")[0]) if Versao else 0
    return ["-fdisable-tree-widening_mul"] if Maior >= 16 else []


def FlagsRt(Widening):
    return ["-std=c11", "-O2", "-ffreestanding", "-nostdlib", "-fno-builtin",
            "-fno-tree-loop-distribute-patterns", "-mno-stack-arg-probe", "-fno-stack-protector",
            "-fno-ident", "-ffunction-sections", "-fdata-sections", "-Wframe-larger-than=4000",
            "-Wall", "-Wextra", "-Werror"] + Widening + ["-DRT_ALVO_WIN", "-I..\\third"]


def FlagsRtl(FlagsWin):
    """Igual ao FLAGS_RTL do .bat: troca o alvo e junta os dois -fno-*."""
    Trocadas = ["-DRT_ALVO_LINUX" if Flag == "-DRT_ALVO_WIN" else Flag for Flag in FlagsWin]
    return Trocadas + ["-fno-asynchronous-unwind-tables", "-fno-unwind-tables"]


def Executar(Comando, Saida):
    print("  " + " ".join(Comando[:3]) + " ... -> " + Saida.name)
    Resultado = subprocess.run(Comando)
    if Resultado.returncode != 0:
        raise SystemExit(f"falhou (rc={Resultado.returncode}): {' '.join(Comando)}")


def CaminhoFonte(Fonte):
    """Grafia do caminho do fonte no .o (o __FILE__ entra no binario). rt_win.c e rt_linux.c seguem
    com barra normal, como nos .o guardados; os demais saem com barra invertida, como no .bat."""
    if Fonte.rsplit("/", 1)[-1] in ("rt_win.c", "rt_linux.c"):
        return Fonte
    return Fonte.replace("/", "\\")


def CompilarRt(Flags, Fonte, Extras, Saida):
    Executar(["gcc", *Flags, *Extras, "-c", CaminhoFonte(Fonte), "-o", str(Saida)], Saida)


def Objcopy(Argumentos, Objeto):
    Executar(["objcopy", *Argumentos, str(Objeto), str(Objeto)], Objeto)


def ConstruirWin(Pasta, Flags):
    CompilarRt(Flags, "../runtime/nativo/rt_ryu.c", [], Pasta / "rt_win_ryu.o")
    CompilarRt(Flags, "../runtime/nativo/rt_legado.c", [], Pasta / "rt_win_legado.o")
    CompilarRt(Flags, "../runtime/nativo/rt_math.c", ["-ffp-contract=off", "-fno-math-errno"], Pasta / "rt_math.o")
    CompilarRt(Flags, "../runtime/nativo/rt_es_win.c", [], Pasta / "rt_win_es.o")
    CompilarRt(Flags, "../runtime/nativo/rt_thread_win.c", [], Pasta / "rt_win_thread.o")
    CompilarRt(Flags, "../runtime/nativo/rt_sync_win.c", [], Pasta / "rt_win_sync.o")
    CompilarRt(Flags, "../runtime/nativo/rt_atomic.c", [], Pasta / "rt_win_atomic.o")
    CompilarRt(Flags, "../runtime/nativo/rt_varena_win.c", [], Pasta / "rt_win_varena.o")
    CompilarRt(Flags, "../runtime/nativo/rt_net_win.c", [], Pasta / "rt_win_net.o")
    CompilarRt(Flags, "../runtime/nativo/rt_perfil.c", [], Pasta / "rt_win_perfil.o")
    CompilarRt(Flags, "../runtime/nativo/rt_curto.c", [], Pasta / "rt_win_curto.o")
    CompilarRt(Flags, "../runtime/nativo/rt_win.c", ["-fno-omit-frame-pointer", "-DFORJA_RT_SEM_RYU", "-DFORJA_DEV", "-DFORJA_RASTREIO"], Pasta / "rt_win_dev.o")
    CompilarRt(Flags, "../runtime/nativo/rt_win.c", ["-DFORJA_RT_SEM_RYU"], Pasta / "rt_win_rel.o")
    CompilarRt(Flags, "../runtime/nativo/rt_win.c", ["-fno-omit-frame-pointer", "-DFORJA_RT_SEM_RYU", "-DFORJA_DEV", "-DFORJA_RASTREIO", "-DFORJA_RT_CRT"], Pasta / "rt_win_dev_crt.o")
    CompilarRt(Flags, "../runtime/nativo/rt_win.c", ["-DFORJA_RT_SEM_RYU", "-DFORJA_RT_CRT"], Pasta / "rt_win_rel_crt.o")
    for Nome in OBJETOS_WIN_BSS:
        Objcopy(OBJCOPY_BSS, Pasta / Nome)


def ConstruirLinux(Pasta, FlagsL):
    CompilarRt(FlagsL, "../runtime/nativo/rt_linux.c", ["-fno-omit-frame-pointer", "-DFORJA_RT_SEM_RYU", "-DFORJA_DEV", "-DFORJA_RASTREIO"], Pasta / "rt_linux_dev.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_linux.c", ["-DFORJA_RT_SEM_RYU"], Pasta / "rt_linux_rel.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_comum_linux.c", [], Pasta / "rt_linux_comum.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_linux_es.c", [], Pasta / "rt_linux_es.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_linux_entrada_cru.c", [], Pasta / "rt_linux_entrada_cru.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_linux_entrada_cru.c", ["-DRT_ENTRADA_PIE"], Pasta / "rt_linux_entrada_pie.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_linux_entrada_libc.c", [], Pasta / "rt_linux_entrada_libc.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_thread_linux.c", [], Pasta / "rt_linux_thread.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_sync_linux.c", [], Pasta / "rt_linux_sync.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_atomic.c", [], Pasta / "rt_linux_atomic.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_varena_linux.c", [], Pasta / "rt_linux_varena.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_net_linux.c", [], Pasta / "rt_linux_net.o")
    CompilarRt(FlagsL, "../runtime/nativo/rt_perfil.c", [], Pasta / "rt_linux_perfil.o")
    for Nome in OBJETOS_LINUX_BSS_STRIP:
        Objcopy(OBJCOPY_BSS, Pasta / Nome)
        Objcopy(["--strip-unneeded"], Pasta / Nome)
    for Nome in OBJETOS_LINUX_RENOME:
        Objcopy([f"--redefine-syms={ARQ_RENOME_MEM}"], Pasta / Nome)
    Executar(["objcopy", f"--redefine-syms={ARQ_RENOME_MEM}", "--strip-unneeded",
              str(Pasta / "rt_win_curto.o"), str(Pasta / "rt_linux_curto.o")], Pasta / "rt_linux_curto.o")


def ConstruirFadec(Pasta, Widening):
    Executar(["gcc", "-std=c11", "-O2", *Widening, "-I..\\third\\fadec", "-c", CaminhoFonte(FADEC_FONTE),
              "-o", str(Pasta / FADEC_SAIDA)], Pasta / FADEC_SAIDA)


def Main():
    Analisador = argparse.ArgumentParser(description="Gera os rt_*.o do runtime nativo e o fadec_envelope.o.")
    Analisador.add_argument("--saida", default=str(PASTA_COMPILER), help="pasta dos objetos (padrao: compiler\\)")
    Argumentos = Analisador.parse_args()
    Pasta = Path(Argumentos.saida).resolve()
    Pasta.mkdir(parents=True, exist_ok=True)
    # cwd = compiler\ para os caminhos ..\runtime e ..\third valerem como no .bat.
    os.chdir(PASTA_COMPILER)
    Widening = GccSemWidening()
    FlagsWin = FlagsRt(Widening)
    FlagsL = FlagsRtl(FlagsWin)
    ConstruirWin(Pasta, FlagsWin)
    ConstruirLinux(Pasta, FlagsL)
    ConstruirFadec(Pasta, Widening)
    print(f"objetos gerados em: {Pasta}")
    return 0


if __name__ == "__main__":
    sys.exit(Main())
