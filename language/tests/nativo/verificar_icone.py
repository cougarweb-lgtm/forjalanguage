"""verificar_icone.py - prova do --icone (e icone do forja.proj) no compilador Forja, no Windows.

Versao: 0.3.0
Changelog: 0.3.0 - casos novos: tipos 3,14,16,24 com versao (16) e manifesto (24); matriz dev e --release com .ico
    pequeno (1 quadro), medio (4) e grande (8, com 256 PNG): exe roda e dll carrega (soma); negativos com mensagem e
    exit != 0 (ausente, truncado, PNG como .ico, alvo x86_64-linux); cache pelo conteudo no forja.proj (sem -> com ->
    sem -> com -> mesmo caminho com conteudo novo); caminho absoluto do .ico nao embutido. Saida: PASSOU/FALHOU por caso.
    0.2.0 - nomes em CamelCase (caixa da casa para Python). 0.1.0 - criacao: .ico de 4 quadros
    (BMP 16, PNG 32, PNG 48, PNG 256) e hello exe + dll; confere FindResource(14, 32512), os RT_ICON iguais aos
    quadros, LoadImage 16/32/48/256, o exe roda, recusas (run com --icone, tipo errado, quadro fora) e o forja.proj.
Uso: python verificar_icone.py <caminho absoluto do forja.exe>
Depende de: Python stdlib + ctypes (kernel32/user32 do Windows). Trabalha so numa pasta temporaria, apagada no fim.
"""
import ctypes
import glob
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from ctypes import wintypes

RT_ICON = 3
RT_GROUP_ICON = 14
ID_GRUPO = 32512
IMAGE_ICON = 1
LR_DEFAULTCOLOR = 0
LOAD_LIBRARY_AS_IMAGE_RESOURCE = 0x20
TAMANHOS_LOAD_IMAGE = (16, 32, 48, 256)
RT_VERSION = 16
RT_MANIFEST = 24
TIPOS_ESPERADOS = [3, 14, 16, 24]

Kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
User32 = ctypes.WinDLL("user32", use_last_error=True)
Kernel32.LoadLibraryExW.restype = wintypes.HMODULE
Kernel32.LoadLibraryExW.argtypes = [wintypes.LPCWSTR, wintypes.HANDLE, wintypes.DWORD]
Kernel32.FreeLibrary.argtypes = [wintypes.HMODULE]
Kernel32.FindResourceW.restype = wintypes.HANDLE
Kernel32.FindResourceW.argtypes = [wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p]
Kernel32.SizeofResource.restype = wintypes.DWORD
Kernel32.SizeofResource.argtypes = [wintypes.HMODULE, wintypes.HANDLE]
Kernel32.LoadResource.restype = wintypes.HGLOBAL
Kernel32.LoadResource.argtypes = [wintypes.HMODULE, wintypes.HANDLE]
Kernel32.LockResource.restype = ctypes.c_void_p
Kernel32.LockResource.argtypes = [wintypes.HGLOBAL]
User32.LoadImageW.restype = wintypes.HANDLE
User32.LoadImageW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
EnumTipoProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p)
Kernel32.EnumResourceTypesW.restype = wintypes.BOOL
Kernel32.EnumResourceTypesW.argtypes = [wintypes.HMODULE, EnumTipoProc, ctypes.c_void_p]
Kernel32.LoadLibraryW.restype = wintypes.HMODULE
Kernel32.LoadLibraryW.argtypes = [wintypes.LPCWSTR]
Kernel32.GetProcAddress.restype = ctypes.c_void_p
Kernel32.GetProcAddress.argtypes = [wintypes.HMODULE, ctypes.c_char_p]


def PngChunk(Tipo, Dados):
    Corpo = Tipo + Dados
    return struct.pack(">I", len(Dados)) + Corpo + struct.pack(">I", zlib.crc32(Corpo) & 0xFFFFFFFF)


def QuadroPng(Tamanho, Semente):
    """PNG RGBA de Tamanho x Tamanho com gradiente que depende da Semente (quadros diferentes entre si)."""
    Linhas = bytearray()
    for Py in range(Tamanho):
        Linhas.append(0)
        for Px in range(Tamanho):
            Linhas += bytes(((Px * 7 + Semente) & 255, (Py * 5) & 255, (Px ^ Py) & 255, 255))
    Ihdr = struct.pack(">IIBBBBB", Tamanho, Tamanho, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + PngChunk(b"IHDR", Ihdr)
            + PngChunk(b"IDAT", zlib.compress(bytes(Linhas))) + PngChunk(b"IEND", b""))


def QuadroBmp(Tamanho):
    """DIB de 32 bits (BITMAPINFOHEADER de 40 bytes), altura dobrada e mascara AND zerada."""
    Cabecalho = struct.pack("<IiiHHIIiiII", 40, Tamanho, Tamanho * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    Pixels = bytearray()
    for Py in range(Tamanho):
        for Px in range(Tamanho):
            Pixels += bytes((Px * 9 & 255, Py * 9 & 255, 128, 255))
    Mascara = bytes(((Tamanho + 31) // 32 * 4) * Tamanho)
    return Cabecalho + Pixels + Mascara


def MontarIco(Quadros):
    """Quadros = lista de (largura, altura, bytes). 256 vira 0 na tabela, como manda o formato."""
    Cab = struct.pack("<HHH", 0, 1, len(Quadros))
    Offset = 6 + 16 * len(Quadros)
    Tabela = b""
    Corpo = b""
    for Largura, Altura, Dados in Quadros:
        Tabela += struct.pack("<BBBBHHII", Largura if Largura < 256 else 0, Altura if Altura < 256 else 0,
                              0, 0, 1, 32, len(Dados), Offset)
        Corpo += Dados
        Offset += len(Dados)
    return Cab + Tabela + Corpo


def GerarIco(Pasta):
    Quadros = [(16, 16, QuadroBmp(16)), (32, 32, QuadroPng(32, 11)),
               (48, 48, QuadroPng(48, 23)), (256, 256, QuadroPng(256, 47))]
    Caminho = os.path.join(Pasta, "icone.ico")
    with open(Caminho, "wb") as Arq:
        Arq.write(MontarIco(Quadros))
    return Caminho, Quadros


def LerRecurso(Modulo, Tipo, Ident):
    Hres = Kernel32.FindResourceW(Modulo, ctypes.c_void_p(Ident), ctypes.c_void_p(Tipo))
    if not Hres:
        return None
    Tam = Kernel32.SizeofResource(Modulo, Hres)
    Ptr = Kernel32.LockResource(Kernel32.LoadResource(Modulo, Hres))
    return ctypes.string_at(Ptr, Tam)


def ConferirBinario(Caminho, Quadros, Rotulo):
    """Confere grupo, RT_ICON e LoadImage do binario carregado como imagem de recurso."""
    Achados = []
    Modulo = Kernel32.LoadLibraryExW(Caminho, None, LOAD_LIBRARY_AS_IMAGE_RESOURCE)
    if not Modulo:
        return [f"{Rotulo}: nao carregou como imagem de recurso (erro {ctypes.get_last_error()})"]
    try:
        Grupo = LerRecurso(Modulo, RT_GROUP_ICON, ID_GRUPO)
        if Grupo is None:
            Achados.append(f"{Rotulo}: FindResource(14, 32512) nao achou o grupo")
        else:
            Qtd = struct.unpack_from("<H", Grupo, 4)[0]
            if Qtd != len(Quadros) or len(Grupo) != 6 + 14 * Qtd:
                Achados.append(f"{Rotulo}: grupo com {Qtd} quadros e {len(Grupo)} bytes (esperado {len(Quadros)})")
        for K, (Largura, Altura, Dados) in enumerate(Quadros, start=1):
            if LerRecurso(Modulo, RT_ICON, K) != Dados:
                Achados.append(f"{Rotulo}: RT_ICON {K} ({Largura}x{Altura}) difere do quadro do .ico")
        for Tamanho in TAMANHOS_LOAD_IMAGE:
            Hicon = User32.LoadImageW(Modulo, ctypes.c_void_p(ID_GRUPO), IMAGE_ICON, Tamanho, Tamanho, LR_DEFAULTCOLOR)
            if not Hicon:
                Achados.append(f"{Rotulo}: LoadImage {Tamanho} devolveu nulo (erro {ctypes.get_last_error()})")
    finally:
        Kernel32.FreeLibrary(Modulo)
    return Achados


def Rodar(Forja, Argumentos, Pasta):
    return subprocess.run([Forja] + Argumentos, cwd=Pasta, capture_output=True, text=True, timeout=600)


def EscreverFontes(Pasta):
    with open(os.path.join(Pasta, "hello.fj"), "w", encoding="utf-8", newline="\n") as Arq:
        Arq.write('proc main() {\n    print("ola")\n}\n')
    with open(os.path.join(Pasta, "lib.fj"), "w", encoding="utf-8", newline="\n") as Arq:
        Arq.write("proc main() {\n}\n\npub export proc soma(a: i32, b: i32) -> i32 {\n    return a + b\n}\n")


def ConferirRecusas(Forja, Pasta, IcoBom):
    """run com --icone recusa; .ico com tipo errado e quadro fora do arquivo saem com 'forja: icone' e a causa."""
    Achados = []
    Hello = os.path.join(Pasta, "hello.fj")
    Rr = Rodar(Forja, ["run", "--icone", IcoBom, Hello], Pasta)
    if Rr.returncode == 0:
        Achados.append("run com --icone deveria recusar")
    Ruim = bytearray(open(IcoBom, "rb").read())
    Ruim[2] = 2
    CaminhoTipo = os.path.join(Pasta, "tipo_errado.ico")
    open(CaminhoTipo, "wb").write(bytes(Ruim))
    Rr = Rodar(Forja, ["build", "--icone", CaminhoTipo, Hello, "-o", os.path.join(Pasta, "x.exe")], Pasta)
    if Rr.returncode == 0 or "forja: icone" not in Rr.stderr or "tipo diferente de 1" not in Rr.stderr:
        Achados.append(f"ico com tipo errado nao foi recusado com a causa (exit {Rr.returncode})")
    Fora = bytearray(open(IcoBom, "rb").read())
    Fora[6 + 8 + 3] = 127  # byte alto do tamanho do quadro 1: tamanho enorme, o offset fica fora do arquivo
    CaminhoFora = os.path.join(Pasta, "fora.ico")
    open(CaminhoFora, "wb").write(bytes(Fora))
    Rr = Rodar(Forja, ["build", "--icone", CaminhoFora, Hello, "-o", os.path.join(Pasta, "x.exe")], Pasta)
    if Rr.returncode == 0 or "fora do arquivo" not in Rr.stderr:
        Achados.append(f"quadro fora do arquivo nao foi recusado com a causa (exit {Rr.returncode})")
    return Achados


def ConferirForjaProj(Forja, Pasta, Ico, Quadros):
    """O mesmo icone pelo forja.proj: 'icone <produto> <arquivo.ico>', caminho relativo a pasta do manifesto."""
    Proj = os.path.join(Pasta, "proj")
    os.makedirs(Proj, exist_ok=True)
    shutil.copy(os.path.join(Pasta, "hello.fj"), Proj)
    shutil.copy(Ico, Proj)
    with open(os.path.join(Proj, "forja.proj"), "w", encoding="utf-8", newline="\n") as Arq:
        Arq.write("saida = saida\nproduto hello exe hello.fj\nicone hello icone.ico\n")
    Rr = Rodar(Forja, ["build", "--project", os.path.join(Proj, "forja.proj"), "--release"], Proj)
    Achados = glob.glob(os.path.join(Proj, "saida", "*hello*.exe"))
    if Rr.returncode != 0 or not Achados:
        return [f"forja.proj com icone falhou (exit {Rr.returncode}): {(Rr.stderr + Rr.stdout).strip()[-300:]}"]
    return ConferirBinario(Achados[0], Quadros, "forja.proj")


def ListarTipos(Modulo):
    """Tipos de recurso na ordem do diretorio do PE: inteiro para ID, texto para nome."""
    Tipos = []

    def Coletar(_Modulo, Tipo, _Param):
        Valor = Tipo or 0
        Tipos.append(Valor if Valor < 0x10000 else ctypes.wstring_at(Valor))
        return True

    Kernel32.EnumResourceTypesW(Modulo, EnumTipoProc(Coletar), None)
    return Tipos


def ConferirTiposVersaoManifesto(Caminho, Rotulo):
    """Tipos na ordem 3,14,16,24; versao (16) com VS_VERSION_INFO e manifesto (24) com assembly."""
    Modulo = Kernel32.LoadLibraryExW(Caminho, None, LOAD_LIBRARY_AS_IMAGE_RESOURCE)
    if not Modulo:
        return [f"{Rotulo}: nao carregou como imagem de recurso (erro {ctypes.get_last_error()})"]
    Achados = []
    try:
        Tipos = ListarTipos(Modulo)
        if Tipos != TIPOS_ESPERADOS:
            Achados.append(f"{Rotulo}: tipos {Tipos} (esperado {TIPOS_ESPERADOS})")
        Versao = LerRecurso(Modulo, RT_VERSION, 1)
        if Versao is None or "VS_VERSION_INFO".encode("utf-16-le") not in Versao:
            Achados.append(f"{Rotulo}: versao (16) ausente ou sem VS_VERSION_INFO")
        Manifesto = LerRecurso(Modulo, RT_MANIFEST, 1)
        if Manifesto is None or (b"<assembly" not in Manifesto and "<assembly".encode("utf-16-le") not in Manifesto):
            Achados.append(f"{Rotulo}: manifesto (24) ausente ou sem <assembly")
    finally:
        Kernel32.FreeLibrary(Modulo)
    return Achados


def ConferirSemIcone(Caminho, Rotulo):
    Modulo = Kernel32.LoadLibraryExW(Caminho, None, LOAD_LIBRARY_AS_IMAGE_RESOURCE)
    if not Modulo:
        return [f"{Rotulo}: nao carregou como imagem de recurso (erro {ctypes.get_last_error()})"]
    try:
        if LerRecurso(Modulo, RT_GROUP_ICON, ID_GRUPO) is not None:
            return [f"{Rotulo}: grupo de icone presente sem --icone"]
    finally:
        Kernel32.FreeLibrary(Modulo)
    return []


def ConferirCaminho(Caminho, CaminhoIco, Rotulo):
    """O caminho absoluto do .ico nao pode ir para o binario (em UTF-8 e em UTF-16, com barra \\ ou /)."""
    with open(Caminho, "rb") as Arq:
        Dados = Arq.read().lower()
    Achados = []
    for Forma in (os.path.abspath(CaminhoIco), os.path.abspath(CaminhoIco).replace("\\", "/")):
        for Codigo in ("utf-8", "utf-16-le"):
            if Forma.lower().encode(Codigo) in Dados:
                Achados.append(f"{Rotulo}: embute o caminho absoluto do .ico ({Codigo})")
    return Achados


def CarregarDll(Caminho, Rotulo):
    """A DLL carrega com LoadLibrary e o export soma (ou forja_soma) devolve 2 + 3 = 5."""
    Modulo = Kernel32.LoadLibraryW(Caminho)
    if not Modulo:
        return [f"{Rotulo}: LoadLibrary falhou (erro {ctypes.get_last_error()})"]
    try:
        Ptr = None
        for Nome in (b"soma", b"forja_soma"):
            Ptr = Kernel32.GetProcAddress(Modulo, Nome)
            if Ptr:
                break
        if not Ptr:
            return [f"{Rotulo}: export soma nao achado (nem forja_soma)"]
        Soma = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_int32, ctypes.c_int32)(Ptr)
        if Soma(2, 3) != 5:
            return [f"{Rotulo}: soma(2, 3) devolveu {Soma(2, 3)}, esperado 5"]
    finally:
        Kernel32.FreeLibrary(Modulo)
    return []


def GerarIcos(Pasta):
    """Os .ico pequeno (1 quadro) e grande (8 quadros, 256 px em PNG); o medio e o GerarIco de sempre."""
    Grupos = {
        "pequeno": [(16, 16, QuadroBmp(16))],
        "grande": [(16, 16, QuadroBmp(16)), (24, 24, QuadroPng(24, 3)), (32, 32, QuadroBmp(32)),
                   (40, 40, QuadroPng(40, 9)), (48, 48, QuadroPng(48, 17)), (64, 64, QuadroPng(64, 29)),
                   (128, 128, QuadroPng(128, 37)), (256, 256, QuadroPng(256, 53))],
    }
    Icos = {}
    for Nome, Quadros in Grupos.items():
        Caminho = os.path.join(Pasta, f"icone_{Nome}.ico")
        with open(Caminho, "wb") as Arq:
            Arq.write(MontarIco(Quadros))
        Icos[Nome] = (Caminho, Quadros)
    return Icos


def ExtraDoModo(Modo):
    return ["--release"] if Modo == "release" else []


def ConferirExeComIcone(Forja, Pasta, Icone, Modo):
    """exe com --icone: grupo e quadros, tipos/versao/manifesto, caminho nao embutido e o exe roda."""
    Nome, Caminho, Quadros = Icone
    Tag = f"{Modo}_{Nome}"
    Exe = os.path.join(Pasta, f"hello_{Tag}.exe")
    Rr = Rodar(Forja, ["build"] + ExtraDoModo(Modo) + ["--icone", Caminho, os.path.join(Pasta, "hello.fj"), "-o", Exe], Pasta)
    if Rr.returncode != 0 or not os.path.isfile(Exe):
        return [f"{Tag} exe: build falhou (exit {Rr.returncode}): {(Rr.stderr + Rr.stdout).strip()[-300:]}"]
    Achados = ConferirBinario(Exe, Quadros, f"{Tag} exe")
    Achados += ConferirTiposVersaoManifesto(Exe, f"{Tag} exe")
    Achados += ConferirCaminho(Exe, Caminho, f"{Tag} exe")
    Rexe = subprocess.run([Exe], capture_output=True, text=True, timeout=60)
    if Rexe.returncode != 0 or Rexe.stdout.strip() != "ola":
        Achados.append(f"{Tag} exe nao roda: exit {Rexe.returncode}, saida {Rexe.stdout!r}")
    return Achados


def ConferirDllComIcone(Forja, Pasta, Icone, Modo):
    """dll com --icone: grupo e quadros, tipos/versao/manifesto, caminho nao embutido e a dll carrega."""
    Nome, Caminho, Quadros = Icone
    Tag = f"{Modo}_{Nome}"
    Dll = os.path.join(Pasta, f"lib_{Tag}.dll")
    Rr = Rodar(Forja, ["build", "--modo", "dll"] + ExtraDoModo(Modo) + ["--icone", Caminho, os.path.join(Pasta, "lib.fj"), "-o", Dll], Pasta)
    if Rr.returncode != 0 or not os.path.isfile(Dll):
        return [f"{Tag} dll: build falhou (exit {Rr.returncode}): {(Rr.stderr + Rr.stdout).strip()[-300:]}"]
    Achados = ConferirBinario(Dll, Quadros, f"{Tag} dll")
    Achados += ConferirTiposVersaoManifesto(Dll, f"{Tag} dll")
    Achados += ConferirCaminho(Dll, Caminho, f"{Tag} dll")
    return Achados + CarregarDll(Dll, f"{Tag} dll")


def ConferirMatriz(Forja, Pasta, Icos, Modo):
    Achados = []
    for Nome, (Caminho, Quadros) in Icos.items():
        Icone = (Nome, Caminho, Quadros)
        Achados += ConferirExeComIcone(Forja, Pasta, Icone, Modo)
        Achados += ConferirDllComIcone(Forja, Pasta, Icone, Modo)
    return Achados


def ConstruirProj(Forja, Proj, Modo):
    """Build do forja.proj com a saida limpa, para o exe achado ser deste build."""
    for Velho in glob.glob(os.path.join(Proj, "saida", "*.exe")):
        os.remove(Velho)
    Rr = Rodar(Forja, ["build", "--project", os.path.join(Proj, "forja.proj")] + ExtraDoModo(Modo), Proj)
    Achados = glob.glob(os.path.join(Proj, "saida", "*hello*.exe"))
    return Rr, (Achados[0] if Achados else None)


def ConferirPassoProj(Forja, Proj, Modo, Passo):
    """Um passo do cache: texto do forja.proj, conteudo do .ico (ou None) e o que o exe deve ter."""
    Rotulo, Texto, Ico, Quadros = Passo
    with open(os.path.join(Proj, "forja.proj"), "w", encoding="utf-8", newline="\n") as Arq:
        Arq.write(Texto)
    if Quadros is not None:
        with open(Ico, "wb") as Arq:
            Arq.write(MontarIco(Quadros))
    Rr, Exe = ConstruirProj(Forja, Proj, Modo)
    if Rr.returncode != 0 or Exe is None:
        return [f"{Rotulo}: build do forja.proj falhou (exit {Rr.returncode}): {(Rr.stderr + Rr.stdout).strip()[-300:]}"]
    Achados = ConferirSemIcone(Exe, Rotulo) if Quadros is None else ConferirBinario(Exe, Quadros, Rotulo)
    return Achados + ConferirCaminho(Exe, Ico, Rotulo)


def ConferirCacheProj(Forja, Pasta, Icos, Modo):
    """Mesmo forja.proj: sem icone -> com A -> sem -> com A -> mesmo caminho com B; cada build reflete o estado."""
    Proj = os.path.join(Pasta, f"cache_{Modo}")
    os.makedirs(Proj, exist_ok=True)
    shutil.copy(os.path.join(Pasta, "hello.fj"), Proj)
    Ico, QuadrosA = Icos["medio"]
    ProjCopia = os.path.join(Proj, "icone.ico")
    shutil.copy(Ico, ProjCopia)
    Base = "saida = saida\nproduto hello exe hello.fj\n"
    Com = Base + "icone hello icone.ico\n"
    Passos = [
        ("sem icone", Base, ProjCopia, None),
        ("com icone A", Com, ProjCopia, QuadrosA),
        ("sem icone (volta)", Base, ProjCopia, None),
        ("com icone A (volta)", Com, ProjCopia, QuadrosA),
        ("mesmo caminho, conteudo B", Com, ProjCopia, Icos["grande"][1]),
    ]
    Achados = []
    for Passo in Passos:
        Achados += ConferirPassoProj(Forja, Proj, Modo, Passo)
    return Achados


def ConferirNegativo(Forja, Pasta, Argumentos, Esperado):
    """Recusa: exit != 0, a mensagem esperada na saida e nenhum .exe gravado pelo build recusado."""
    Saida = Argumentos[Argumentos.index("-o") + 1]
    if os.path.exists(Saida):
        os.remove(Saida)
    Rr = Rodar(Forja, Argumentos, Pasta)
    Texto = Rr.stdout + Rr.stderr
    Achados = []
    if Rr.returncode == 0:
        Achados.append("build deveria recusar (exit 0)")
    if Esperado not in Texto:
        Achados.append(f"mensagem sem '{Esperado}': {Texto.strip()[:200]!r}")
    if os.path.exists(Saida):
        Achados.append("saida gravada mesmo com o build recusado")
    return Achados


def CasosNegativos(Forja, Pasta, Ico):
    """Lista de (nome, achados): .ico ausente, truncado, PNG renomeado e alvo x86_64-linux."""
    Hello = os.path.join(Pasta, "hello.fj")
    Saida = os.path.join(Pasta, "negativo.exe")
    Ausente = os.path.join(Pasta, "nao_existe.ico")
    Truncado = os.path.join(Pasta, "truncado.ico")
    PngComIco = os.path.join(Pasta, "png_como_ico.ico")
    with open(Ico, "rb") as Arq:
        Dados = Arq.read()
    with open(Truncado, "wb") as Arq:
        Arq.write(Dados[:len(Dados) // 2])
    with open(PngComIco, "wb") as Arq:
        Arq.write(QuadroPng(32, 5))
    Casos = [
        ("negativo: .ico ausente", ["build", "--icone", Ausente, Hello, "-o", Saida], "forja: icone"),
        ("negativo: .ico truncado", ["build", "--icone", Truncado, Hello, "-o", Saida], "fora do arquivo"),
        ("negativo: PNG renomeado para .ico", ["build", "--icone", PngComIco, Hello, "-o", Saida], "nao e um .ico"),
        ("negativo: alvo x86_64-linux", ["build", "--target", "x86_64-linux", "--icone", Ico, Hello, "-o", Saida],
         "--icone nao existe no alvo x86_64-linux"),
    ]
    return [(Nome, ConferirNegativo(Forja, Pasta, Argumentos, Esperado)) for Nome, Argumentos, Esperado in Casos]


def Imprimir(Resultados):
    """Uma linha PASSOU/FALHOU por caso; achados de caso que falhou logo abaixo. Devolve o exit code."""
    Falhou = False
    for Nome, Achados in Resultados:
        if Achados:
            Falhou = True
            print(f"FALHOU {Nome}")
            for Linha in Achados:
                print("  - " + Linha)
        else:
            print(f"PASSOU {Nome}")
    return 1 if Falhou else 0


def Main(Argv):
    if len(Argv) != 2 or not os.path.isfile(Argv[1]):
        print("uso: python verificar_icone.py <caminho absoluto do forja.exe>")
        return 2
    Forja = os.path.abspath(Argv[1])
    Pasta = tempfile.mkdtemp(prefix="verificar_icone_")
    Resultados = []
    try:
        EscreverFontes(Pasta)
        Ico, Quadros = GerarIco(Pasta)
        Icos = GerarIcos(Pasta)
        Icos["medio"] = (Ico, Quadros)
        Resultados.append(("matriz dev: exe e dll x pequeno/medio/grande", ConferirMatriz(Forja, Pasta, Icos, "dev")))
        Resultados.append(("matriz --release: exe e dll x pequeno/medio/grande", ConferirMatriz(Forja, Pasta, Icos, "release")))
        Resultados += CasosNegativos(Forja, Pasta, Ico)
        Resultados.append(("recusas ja existentes (run --icone, tipo errado, quadro fora)", ConferirRecusas(Forja, Pasta, Ico)))
        Resultados.append(("forja.proj com icone (release)", ConferirForjaProj(Forja, Pasta, Ico, Quadros)))
        Resultados.append(("cache forja.proj dev: sem -> com -> sem -> com -> conteudo trocado", ConferirCacheProj(Forja, Pasta, Icos, "dev")))
        Resultados.append(("cache forja.proj release: sem -> com -> sem -> com -> conteudo trocado", ConferirCacheProj(Forja, Pasta, Icos, "release")))
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Imprimir(Resultados)


if __name__ == "__main__":
    sys.exit(Main(sys.argv))
