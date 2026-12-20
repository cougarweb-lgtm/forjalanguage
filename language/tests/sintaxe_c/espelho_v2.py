# espelho_v2.py -- espelho v1 x v2 das ferramentas (ast, consultar, editar, fmt, fix): fatia H do plano F3a
"""Copia as fixtures de uma suite para %TEMP%\\fj_prova_v2_*, duas vezes: `orig` (v1, como esta) e `esp`
(migrada com `forja migrate --syntax v2 --apply`). Roda as mesmas consultas nos dois lados e compara as saidas
depois de normalizar: caminhos da pasta temporaria viram <RAIZ>, colunas e offsets somem, as LINHAS ficam.

Uso:
    python espelho_v2.py --forja <forja.exe> --suite ast|consultar|editar|fmt|fix [--modo tudo|misto] [--so <trecho>] [--jobs N] [--manter]
    python espelho_v2.py --forja <forja.exe> --suite <suite> --identidade
        (espelho = copia v1 sem migrar: prova do proprio harness; tem de dar 100% ok)

Modos: tudo = todo .fj da unidade vira v2; misto = o arquivo raiz (a unidade, ou main.fj numa pasta) fica v1 e
       os demais .fj viram v2. Unidade de arquivo unico em misto nao tem modulo importado: o espelho sai igual ao original.
       fmt: a saida v1 do original vai a v2 (`migrate --syntax v2`): fmt(migrate(antes)) == migrate(depois), sem volta.
Casos: <suite>/<unidade>#<consulta>. Classes:
    ok       rc e saida normalizada iguais
    recusa   o original aceita (rc 0) e o espelho recusa (rc diferente)
    diverge  saida ou rc diferentes sem ser recusa (inclui volta do fmt nao convertida)
    erro     falha do harness: espelho nao montado (migrate recusou), crash (rc fora de 0..255) ou timeout
Saida: uma linha por caso, totais, ate 15 detalhes; exit 1 se houver caso que nao seja ok; exit 2 se nenhum caso.
A pasta temporaria tem o prefixo fj_prova_v2_ e some no fim (--manter guarda).
Versao: 0.1.0
Changelog: 0.1.0 - plano F3a fatia H: primeira versao (suites ast, consultar, editar, fmt, fix; --identidade; --modo tudo|misto).
           0.2.0 - F3 fatia C: o lado esp leva o texto v2 (assinatura, tipo, retorno) de volta ao v1 antes de comparar, e a chave sintaxe v2 conta como v1 (diferenca de dialeto esperada, nao divergencia).
           0.3.0 - F3 fatia B: a suite fmt compara direto em v2 (fmt nativo), sem voltar a v1.
           0.4.0 - F3 fatia D: a suite editar ganha o caso #cadeia (edit --apply em sequencia; check, AST e texto equivalentes apos cada passo; recusa de mover entre dialetos no misto).
Verificacao: python espelho_v2.py --forja <forja_f1.exe> --suite fmt --identidade
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

VERSAO = "0.4.0"
LANG = Path(__file__).resolve().parents[2]
PREFIXO_TEMP = "fj_prova_v2_"
TEMPO_MAX = 120
MAX_DETALHES = 15
CHAVES_COLUNA = {"pos", "fim", "pos_nome", "op_pos", "coluna", "coluna_fim", "col", "offset", "off"}
OPS_EDITAR = {
    "proj": [{"op": "renomear", "id": "geo/vetor:somar_vetor", "novo": "juntar_vetores"}],
    "proj2": [{"op": "renomear", "id": "calc/aritmetica:dobrar", "novo": "duplicar"}],
}


MARCA = b"/* forja v2 */"


def Const(Nome, Publico=True):
    Pub = "pub " if Publico else ""
    return {"v1": f"{Pub}const {Nome}: i32 = 7", "v2": f"{Pub}const i32 {Nome} = 7;"}


def Proc(Nome):
    return {"v1": f"pub proc {Nome}(n: i32) -> i32 {{\n    return n + 1\n}}", "v2": f"pub function {Nome}(i32 n): i32 {{\n    return n + 1;\n}}"}


def Inserir(Modulo, Texto, **Lugar):
    """'arq' escolhe o dialeto do texto pelo arquivo do lado; o modulo vai no ops.json."""
    Op = {"op": "inserir_decl", "modulo": Modulo, "texto": Texto, "arq": f"{Modulo}.fj"}
    Op.update(Lugar or {"no_fim": True})
    return Op


TOPO = {"no_inicio_depois_dos_imports": True}
# cadeia de edicoes aplicadas em sequencia (--apply) com check e comparacao de AST depois de cada uma
CADEIA = {
    "proj": [
        [Inserir("geo/vetor", Const("NOVA_A"), **TOPO)],
        [Inserir("geo/vetor", Proc("nova_b"))],
        [{"op": "inserir_decl", "antes_de": "main:Faixa", "texto": Const("NOVA_M", False), "arq": "main.fj"}],
        [Inserir("geo/forma", Const("NOVA_F"), **TOPO)],
        [{"op": "remover_decl", "id": "main:NOVA_M"}],
        [{"op": "remover_decl", "id": "geo/vetor:NOVA_A"}],
        [{"op": "mover_decl", "id": "util/conta:dobro", "para": "geo/vetor"}],
        [{"op": "renomear", "id": "geo/vetor:dobro", "novo": "duplo"}],
        [{"op": "trocar_corpo", "id": "geo/vetor:duplo", "texto": {"v1": "    return n + n", "v2": "    return n + n;"}, "arq": "geo/vetor.fj"}],
        [{"op": "mover_decl", "id": "geo/vetor:duplo", "para": "util/conta"}],
        [{"op": "renomear", "id": "Vetor.ex", "novo": "px"}],
        [{"op": "renomear", "id": "acumular.passo", "novo": "incremento"}],
        [{"op": "renomear", "id": "Vetor", "novo": "Vec2"}],
    ],
    "proj2": [
        [Inserir("calc/aritmetica", Const("NOVA_A"), **TOPO)],
        [Inserir("calc/aritmetica", Proc("nova_b"))],
        [Inserir("util/texto", Const("NOVA_T"), **TOPO)],
        [{"op": "inserir_decl", "antes_de": "main:PASSOS", "texto": Const("NOVA_M", False), "arq": "main.fj"}],
        [{"op": "remover_decl", "id": "main:NOVA_M"}],
        [{"op": "remover_decl", "id": "main:PASSOS"}],
        [{"op": "remover_decl", "id": "obsoleta"}],
        [{"op": "remover_decl", "id": "calc/formas:sobra"}],
        [{"op": "mover_decl", "id": "calc/formas:codigo_da_cor", "para": "util/texto"}],
        [{"op": "remover_decl", "id": "legenda"}],
        [{"op": "mover_decl", "id": "calc/aritmetica:somar_par", "para": "calc/formas"}],
        [{"op": "remover_decl", "id": "calc/aritmetica:NOVA_A"}],
    ],
}
# mover do arquivo raiz para um modulo: no modo misto (raiz v1, modulo v2) tem de ser recusado
CRUZADO = {"proj2": {"op": "mover_decl", "id": "main:rotulo", "para": "util/texto"}, "proj": {"op": "mover_decl", "id": "main:faixa_de", "para": "util/conta"}}


@dataclass(frozen=True)
class Consulta:
    Nome: str
    Argumentos: tuple
    Stdin: bool = False   # True: a entrada e o conteudo da unidade
    Ida: bool = False     # True: a saida .fj do original vai a v2 antes de comparar: fmt(migrate(antes)) == migrate(depois)


@dataclass
class Unidade:
    Origem: Path
    Tipo: str
    Orig: Path
    Esp: Path
    Erro: str = ""


def ListarAst():
    return sorted((LANG / "tests" / "semantica").glob("ok_*.fj")) + sorted((LANG / "tests" / "sintaxe").glob("ok_*.fj"))


def ListarFmt():
    return sorted((LANG / "tests" / "fmt" / "casos").glob("*.antes.fj"))


def ListarFix():
    return sorted((LANG / "tests" / "semantica").glob("err_*.fj"))


def ListarConsultar():
    return [LANG / "tests" / "consultar" / Nome for Nome in ("proj", "proj2", "std_todas")]


def ListarEditar():
    return [LANG / "tests" / "editar" / Nome for Nome in ("proj", "proj2")]


SUITES = {
    "ast": (ListarAst, "arquivo", (Consulta("ast", ("ast", "{U}")),)),
    "consultar": (ListarConsultar, "pasta", (
        Consulta("map", ("map", "--json", "{U}")),
        Consulta("imports", ("query", "imports", "{U}")),
        Consulta("tests", ("query", "tests", "{U}")),
        Consulta("entry", ("query", "entry", "{U}")),
        Consulta("symbols-main", ("query", "symbols", "main", "{U}")),
    )),
    "editar": (ListarEditar, "pasta", (
        Consulta("edit", ("edit", ".", "--ops", "{OPS}")),
        Consulta("check", ("check", "main.fj")),
    )),
    "fmt": (ListarFmt, "arquivo", (Consulta("fmt-stdin", ("fmt", "--stdin"), Stdin=True, Ida=True),)),
    "fix": (ListarFix, "arquivo", (
        Consulta("fix", ("fix", "{U}")),
        Consulta("fix-provavel", ("fix", "{U}", "--also-likely")),
    )),
}


def Trecho(Bruto):
    Texto = Bruto.decode("utf-8", "replace") if isinstance(Bruto, bytes) else str(Bruto or "")
    return " ".join(Texto.split())[:200]


def JsonDe(Bruto):
    try:
        return json.loads(Bruto.decode("utf-8", "replace"))
    except ValueError:
        return None


def CopiarUnidade(Origem, Destino):
    if Origem.is_dir():
        shutil.copytree(Origem, Destino, dirs_exist_ok=True)
    else:
        Destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Origem, Destino)


def Rodar(Forja, Argumentos, Cwd, Entrada=None):
    Extra = {"input": Entrada} if Entrada is not None else {"stdin": subprocess.DEVNULL}
    try:
        Proc = subprocess.run([str(Forja), *Argumentos], cwd=str(Cwd), capture_output=True, timeout=TEMPO_MAX, **Extra)
    except subprocess.TimeoutExpired:
        return None, b"", b"", "timeout"
    return Proc.returncode, Proc.stdout, Proc.stderr, ""


def Migrar(Forja, Sintaxe, Arquivos):
    """Motivo vazio se tudo convertido; senao o motivo da falha."""
    if not Arquivos:
        return ""
    Rc, Saida, Err, Erro = Rodar(Forja, ["migrate", "--syntax", Sintaxe, "--apply", "--json", *map(str, Arquivos)], Arquivos[0].parent)
    if Erro:
        return f"migrate {Erro}"
    Dado = JsonDe(Saida)
    if Rc != 0 or not isinstance(Dado, dict) or Dado.get("nao_convertiveis", 0):
        return f"migrate v{Sintaxe} rc={Rc}: {Trecho(Err or Saida)}"
    return ""


def IrV2(Forja, PastaVolta, Indice, Saida):
    """Devolve (bytes em v2, motivo). Usado so para comparar a saida do fmt do original."""
    Arquivo = PastaVolta / f"ida_{Indice}.fj"
    Arquivo.write_bytes(Saida)
    Motivo = Migrar(Forja, "v2", [Arquivo])
    if Motivo:
        return None, Motivo
    return Arquivo.read_bytes(), ""


def PrepararUnidade(Forja, Origem, Tipo, Modo, Raiz, Identidade):
    Rel = Origem.relative_to(LANG)
    Unidade_ = Unidade(Origem=Origem, Tipo=Tipo, Orig=Raiz / "orig" / Rel, Esp=Raiz / "esp" / Rel)
    CopiarUnidade(Origem, Unidade_.Orig)
    CopiarUnidade(Origem, Unidade_.Esp)
    if Identidade:
        return Unidade_
    Fj = sorted(Unidade_.Esp.rglob("*.fj")) if Tipo == "pasta" else [Unidade_.Esp]
    if Modo == "misto":
        RaizFj = Unidade_.Esp / "main.fj" if Tipo == "pasta" else Unidade_.Esp
        Fj = [Arq for Arq in Fj if Arq != RaizFj]
    Unidade_.Erro = Migrar(Forja, "v2", Fj)
    return Unidade_


def VariantesDe(Raiz):
    Bases = {Raiz, Raiz.replace("\\", "/"), Raiz.replace("/", "\\")}
    Resolvida = str(Path(Raiz).resolve())
    Bases |= {Resolvida, Resolvida.replace("\\", "/")}
    Variantes = set()
    for Base in Bases:
        Variantes.add(Base)
        Variantes.add(json.dumps(Base)[1:-1])
    return sorted(Variantes, key=len, reverse=True)


def LimparPosicoes(Dado):
    if isinstance(Dado, dict):
        Saida = {}
        for Chave, Valor in Dado.items():
            if Chave in CHAVES_COLUNA and isinstance(Valor, list):
                Saida[Chave] = LimparPosicoes(Valor[:1])
            elif Chave in CHAVES_COLUNA and isinstance(Valor, int):
                continue
            elif Chave == "bytes" and isinstance(Valor, int):
                # total de bytes do mapa: a marca v2 (14 bytes) e o espacamento da migracao mudam o tamanho do arquivo
                continue
            else:
                Saida[Chave] = LimparPosicoes(Valor)
        return Saida
    if isinstance(Dado, list):
        return [LimparPosicoes(Item) for Item in Dado]
    return Dado


CHAVES_DIALETO = ("assinatura", "tipo", "retorno")


def SepararTopo(Texto, Sep):
    """Parte Texto em Sep so fora de (), [] e {} (profundidade 0)."""
    Partes, Prof, Ini, Pos = [], 0, 0, 0
    while Pos < len(Texto):
        Ch = Texto[Pos]
        if Ch in "([{":
            Prof += 1
        elif Ch in ")]}":
            Prof -= 1
        elif Prof == 0 and Texto.startswith(Sep, Pos):
            Partes.append(Texto[Ini:Pos])
            Pos += len(Sep)
            Ini = Pos
            continue
        Pos += 1
    Partes.append(Texto[Ini:])
    return Partes


def TipoV1(Tipo):
    """Texto de tipo do dialeto v2 no v1: *T -> ^T, ?*T -> ?^T, function(...): R -> proc(...) -> R."""
    Tipo = Tipo.replace("?*", "?^")
    Tipo = re.sub(r"(^|[\s(\[,^*?])\*", lambda m: m.group(1) + "^", Tipo)
    Tipo = Tipo.replace("function(", "proc(")
    return re.sub(r"\)\: ", ") -> ", Tipo)


def AssinaturaV1(Texto):
    """Assinatura v2 no v1. v1 (`proc f(...)`, `const N: T`) passa intacta; so a forma v2 e reescrita."""
    if re.match(r"^const [A-Za-z_]\w*: ", Texto):
        return Texto
    if Texto.startswith("const "):
        Tipo, Nome = Texto[len("const "):].rsplit(" ", 1)
        return f"const {Nome}: {TipoV1(Tipo)}"
    if not Texto.startswith("function "):
        return Texto
    Resto = Texto[len("function "):]
    Abre = Resto.index("(")
    Prof, Fecha = 0, Abre
    for Pos in range(Abre, len(Resto)):
        if Resto[Pos] == "(":
            Prof += 1
        elif Resto[Pos] == ")":
            Prof -= 1
            if Prof == 0:
                Fecha = Pos
                break
    Params = []
    for Parte in SepararTopo(Resto[Abre + 1:Fecha], ", ") if Resto[Abre + 1:Fecha] else []:
        Pedaco = SepararTopo(Parte, " = ")
        Decl, Padrao = Pedaco[0], " = ".join(Pedaco[1:])
        Tipo, Nome = Decl.rsplit(" ", 1)
        Params.append(f"{Nome}: {TipoV1(Tipo)}" + (f" = {Padrao}" if Padrao else ""))
    Cauda = Resto[Fecha + 1:]
    Retorno = f" -> {TipoV1(Cauda[2:])}" if Cauda.startswith(": ") else Cauda
    return f"proc {Resto[:Abre]}({', '.join(Params)})" + Retorno


def CanonDialeto(Dado):
    """Lado espelho: leva o texto v2 de volta ao v1 (assinatura, tipo, retorno) e conta a chave sintaxe como v1."""
    if isinstance(Dado, dict):
        Saida = {}
        for Chave, Valor in Dado.items():
            if Chave == "sintaxe" and Valor == "v2":
                Saida[Chave] = "v1"
            elif Chave in CHAVES_DIALETO and isinstance(Valor, str):
                Saida[Chave] = AssinaturaV1(Valor) if Chave == "assinatura" else TipoV1(Valor)
            else:
                Saida[Chave] = CanonDialeto(Valor)
        return Saida
    if isinstance(Dado, list):
        return [CanonDialeto(Item) for Item in Dado]
    return Dado


def Normalizar(Bruto, Raiz, Espelho=False):
    Texto = Bruto.decode("utf-8", "replace")
    for Variante in VariantesDe(Raiz):
        Texto = Texto.replace(Variante, "<RAIZ>")
    Dado = JsonDe(Texto.encode("utf-8"))
    if Dado is not None:
        if Espelho:
            Dado = CanonDialeto(Dado)
        return json.dumps(LimparPosicoes(Dado), ensure_ascii=False, indent=1, sort_keys=True)
    Texto = re.sub(r":(\d+):\d+", r":\1:_", Texto)
    return re.sub(r"\b(coluna|col|offset|off)(\s*[:=]?\s*)\d+", r"\1\2_", Texto)


def PrimeiraDiferenca(A, B):
    LinhasA, LinhasB = A.splitlines(), B.splitlines()
    for Indice in range(max(len(LinhasA), len(LinhasB))):
        X = LinhasA[Indice] if Indice < len(LinhasA) else "<fim>"
        Y = LinhasB[Indice] if Indice < len(LinhasB) else "<fim>"
        if X != Y:
            return f"linha {Indice + 1}: orig={X[:100]!r} esp={Y[:100]!r}"
    return ""


def ExecutarLado(Forja, Unidade_, Raiz, Lado, Consulta_, PastaVolta, Indice):
    Caminho = Unidade_.Orig if Lado == "orig" else Unidade_.Esp
    Cwd = Caminho if Unidade_.Tipo == "pasta" else Caminho.parent
    Ops = Raiz / "ops" / f"{Unidade_.Origem.name}.json"
    Trocas = {"{U}": str(Caminho), "{OPS}": str(Ops)}
    Argumentos = [Trocas.get(Item, Item) for Item in Consulta_.Argumentos]
    Entrada = Caminho.read_bytes() if Consulta_.Stdin else None
    Rc, Saida, Err, Erro = Rodar(Forja, Argumentos, Cwd, Entrada)
    Aviso = ""
    if Lado == "orig" and Consulta_.Ida and Rc == 0 and not Erro and Unidade_.Orig.read_bytes() != Unidade_.Esp.read_bytes():
        Ida, Motivo = IrV2(Forja, PastaVolta, Indice, Saida)
        if Motivo:
            Aviso = f"ida do fmt nao convertida: {Motivo}"
        else:
            Saida = Ida
    if Erro:
        return {"rc": Rc, "out": "", "err": "", "erro": Erro, "aviso": Aviso}
    RaizLado = str(Raiz / Lado)
    Espelho = Lado == "esp"
    if Consulta_.Ida and Rc == 0:
        # a marca toma a 1a linha: se o `antes` abria com linha em branco, ela fica depois da marca; se nao, a marca divide a linha com o codigo
        Saida = re.sub(rb"\A/\* forja v2 \*/\s+", b"/* forja v2 */ ", Saida)
    return {"rc": Rc, "out": Normalizar(Saida, RaizLado, Espelho), "err": Normalizar(Err, RaizLado, Espelho), "erro": "", "aviso": Aviso}


def Classificar(Ro, Re):
    if Ro["erro"]:
        return "erro", f"original: {Ro['erro']}"
    if Re["erro"]:
        return "erro", f"espelho: {Re['erro']}"
    for Lado, Resultado in (("original", Ro), ("espelho", Re)):
        if not 0 <= Resultado["rc"] <= 255:
            return "erro", f"{Lado} crash rc={Resultado['rc']}"
    if Ro["aviso"]:
        return "diverge", Ro["aviso"]
    if (Ro["rc"], Ro["out"], Ro["err"]) == (Re["rc"], Re["out"], Re["err"]):
        return "ok", ""
    if Ro["rc"] == 0 and Re["rc"] != 0:
        return "recusa", f"espelho rc={Re['rc']}: {Trecho(Re['err'] or Re['out'])}"
    Motivo = PrimeiraDiferenca(Ro["out"], Re["out"]) or PrimeiraDiferenca(Ro["err"], Re["err"])
    return "diverge", f"rc {Ro['rc']}->{Re['rc']}; {Motivo or 'saida difere'}"


def SemTextoDeFonte(Saida):
    """Saida do edit: diff e texto antigo citam o fonte, que difere por dialeto (o texto gravado e conferido no caso #cadeia)."""
    Dado = JsonDe(Saida.encode("utf-8"))
    if not isinstance(Dado, dict):
        return Saida
    Dado.pop("diff", None)
    for Edicao in Dado.get("edicoes", []):
        for Item in Edicao.get("edicoes", [Edicao]):
            Item.pop("antigo", None)
    return json.dumps(Dado, ensure_ascii=False, indent=1, sort_keys=True)


def RodarCaso(Forja, Raiz, Unidade_, Consulta_, PastaVolta, Indice):
    Ro = ExecutarLado(Forja, Unidade_, Raiz, "orig", Consulta_, PastaVolta, Indice)
    Re = ExecutarLado(Forja, Unidade_, Raiz, "esp", Consulta_, PastaVolta, Indice)
    if Consulta_.Nome == "edit":
        Ro["out"], Re["out"] = SemTextoDeFonte(Ro["out"]), SemTextoDeFonte(Re["out"])
    return Classificar(Ro, Re)


def EhV2(Arquivo):
    return Arquivo.read_bytes().startswith(MARCA)


def Fotografia(Pasta):
    return {Arq.relative_to(Pasta).as_posix(): Arq.read_bytes() for Arq in sorted(Pasta.rglob("*.fj"))}


def AplicarOps(Forja, Pasta, Ops, ArquivoOps):
    """Escolhe o texto de cada operacao pelo dialeto do arquivo deste lado e roda `edit --apply`."""
    Prontas = []
    for Op in Ops:
        Copia = {Chave: Valor for Chave, Valor in Op.items() if Chave != "arq"}
        if isinstance(Copia.get("texto"), dict):
            Copia["texto"] = Copia["texto"]["v2" if EhV2(Pasta / Op["arq"]) else "v1"]
        Prontas.append(Copia)
    ArquivoOps.write_text(json.dumps(Prontas), encoding="utf-8")
    return Rodar(Forja, ["edit", ".", "--ops", str(ArquivoOps), "--apply"], Pasta)


def Compacto(Bytes):
    return [Linha.rstrip() for Linha in Bytes.decode("utf-8").replace("\r", "").split("\n") if Linha.strip()]


def CompararLados(Forja, Orig, Esp, PastaVolta, Marcados):
    """Motivo vazio se os dois lados sao equivalentes: check ok, mesma AST, marca no lugar e mesmo texto (a menos de linhas em branco)."""
    Saidas = []
    for Pasta in (Orig, Esp):
        Rc, Saida, Err, Erro = Rodar(Forja, ["check", "main.fj"], Pasta)
        if Erro or Rc != 0:
            return f"check {Pasta.parent.name} rc={Rc}: {Trecho(Saida or Err)}"
        Rc, Saida, Err, Erro = Rodar(Forja, ["ast", "--no-pos", "--project", "main.fj"], Pasta)
        Saidas.append(Normalizar(Saida, str(Pasta)))
    if Saidas[0] != Saidas[1]:
        return f"AST difere: {PrimeiraDiferenca(*Saidas)}"
    for Nome in Marcados:
        Texto = (Esp / Nome).read_bytes()
        if not Texto.startswith(MARCA) or Texto.count(MARCA) != 1:
            return f"{Nome}: marca fora do comeco"
        Volta = PastaVolta / "equivalente.fj"
        Volta.write_bytes((Orig / Nome).read_bytes())
        Motivo = Migrar(Forja, "v2", [Volta])
        if Motivo:
            return f"{Nome}: o original editado nao converte: {Motivo}"
        A, B = Compacto(Volta.read_bytes()), Compacto(Texto)
        # a marca divide a linha com o codigo quando o arquivo nao abria com linha em branco: compara como um texto so
        if " ".join(A).split() != " ".join(B).split():
            return f"{Nome}: texto difere: {PrimeiraDiferenca(chr(10).join(A), chr(10).join(B))}"
    return ""


def RodarCadeia(Forja, Raiz, Unidade_):
    Nome = Unidade_.Origem.name
    Base = Raiz / "cadeia" / Nome
    Orig, Esp = Base / "orig" / Nome, Base / "esp" / Nome
    CopiarUnidade(Unidade_.Orig, Orig)
    CopiarUnidade(Unidade_.Esp, Esp)
    Marcados = [Rel for Rel, Texto in Fotografia(Esp).items() if Texto.startswith(MARCA)]
    ArquivoOps = Base / "ops.json"
    if Marcados and "main.fj" not in Marcados:
        Antes = Fotografia(Esp)
        Rc, Saida, Err, Erro = AplicarOps(Forja, Esp, [CRUZADO[Nome]], ArquivoOps)
        if Rc != 1 or b"migrate" not in Saida + Err or Fotografia(Esp) != Antes:
            return "diverge", f"mover entre dialetos sem recusa: rc={Rc} {Trecho(Saida or Err)}"
    for Passo, Ops in enumerate(CADEIA[Nome], 1):
        Resultados = [AplicarOps(Forja, Pasta, Ops, ArquivoOps) for Pasta in (Orig, Esp)]
        Rotulo = f"passo {Passo} ({Ops[0]['op']})"
        if Resultados[0][0] != 0:
            return "erro", f"{Rotulo}: original rc={Resultados[0][0]} {Trecho(Resultados[0][1])}"
        if Resultados[1][0] != 0:
            return "recusa", f"{Rotulo}: espelho rc={Resultados[1][0]} {Trecho(Resultados[1][1] or Resultados[1][2])}"
        Motivo = CompararLados(Forja, Orig, Esp, Base, Marcados)
        if Motivo:
            return "diverge", f"{Rotulo}: {Motivo}"
    return "ok", ""


def Principal(Argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    Ap = argparse.ArgumentParser(description="Espelho v1 x v2 das ferramentas (fatia H do plano F3a).")
    Ap.add_argument("--forja", required=True)
    Ap.add_argument("--suite", required=True, choices=sorted(SUITES))
    Ap.add_argument("--modo", default="tudo", choices=["tudo", "misto"])
    Ap.add_argument("--so", default="")
    Ap.add_argument("--jobs", type=int, default=6)
    Ap.add_argument("--identidade", action="store_true")
    Ap.add_argument("--manter", action="store_true")
    A = Ap.parse_args(Argv)
    Forja = Path(A.forja).resolve()
    if not Forja.is_file():
        print(f"forja nao encontrado: {Forja}")
        return 2
    Listar, Tipo, Consultas = SUITES[A.suite]
    Raiz = Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    try:
        if A.suite == "editar":
            PastaOps = Raiz / "ops"
            PastaOps.mkdir(parents=True, exist_ok=True)
            for Nome, Operacoes in OPS_EDITAR.items():
                (PastaOps / f"{Nome}.json").write_text(json.dumps(Operacoes), encoding="utf-8")
        PastaVolta = Raiz / "volta"
        PastaVolta.mkdir(parents=True, exist_ok=True)
        Modo = "identidade" if A.identidade else A.modo
        with ThreadPoolExecutor(A.jobs) as Pool:
            Unidades = list(Pool.map(lambda Origem: PrepararUnidade(Forja, Origem, Tipo, A.modo, Raiz, A.identidade), Listar()))
        Casos = []
        for Unidade_ in Unidades:
            for Consulta_ in Consultas:
                Id = f"{A.suite}/{Unidade_.Origem.relative_to(LANG).as_posix()}#{Consulta_.Nome}"
                if A.so in Id:
                    Casos.append((Id, Unidade_, Consulta_))
        if A.suite == "editar":
            Cadeia = Consulta("cadeia", ())
            for Unidade_ in Unidades:
                Id = f"{A.suite}/{Unidade_.Origem.relative_to(LANG).as_posix()}#{Cadeia.Nome}"
                if A.so in Id:
                    Casos.append((Id, Unidade_, Cadeia))
        if not Casos:
            print(f"nenhum caso (suite={A.suite}, so={A.so!r})")
            return 2

        def Tarefa(Par):
            Indice, (Id, Unidade_, Consulta_) = Par
            if Unidade_.Erro:
                return "erro", f"espelho nao montado: {Unidade_.Erro}"
            if Consulta_.Nome == "cadeia":
                return RodarCadeia(Forja, Raiz, Unidade_)
            return RodarCaso(Forja, Raiz, Unidade_, Consulta_, PastaVolta, Indice)

        with ThreadPoolExecutor(A.jobs) as Pool:
            Resultados = list(Pool.map(Tarefa, enumerate(Casos)))
        Contagem = {"ok": 0, "diverge": 0, "recusa": 0, "erro": 0}
        Detalhes = []
        print(f"espelho_v2 {VERSAO} | suite={A.suite} | modo={Modo} | forja={Forja.name}")
        for (Id, _, _), (Classe, Motivo) in zip(Casos, Resultados):
            Contagem[Classe] += 1
            print(f"{Classe:<8} {Id}")
            if Classe != "ok":
                Detalhes.append(f"{Id}: {Motivo}")
        Total = len(Casos)
        print(f"TOTAL casos={Total} ok={Contagem['ok']} diverge={Contagem['diverge']} recusa={Contagem['recusa']} erro={Contagem['erro']}")
        if Detalhes:
            print(f"DETALHES (ate {MAX_DETALHES}):")
            for Linha in Detalhes[:MAX_DETALHES]:
                print(f"  - {Linha}")
        if A.manter:
            print(f"pasta mantida: {Raiz}")
        return 0 if Total == Contagem["ok"] else 1
    finally:
        if not A.manter:
            shutil.rmtree(Raiz, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(Principal())
