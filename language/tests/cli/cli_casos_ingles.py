"""Casos de cli da linha de comando em ingles (0.48.0): cada forma em ingles devolve o mesmo que a forma em portugues.

Importado pelo motor verificar_cli.py; as funcoes comuns vem de la.

Regras:
  - --version e --versao: exit 0, stdout igual byte a byte, no formato 'forja X (Linguagem vY)' (sem fixar o numero, que muda a cada corte).
  - --help e -h: exit 0, stdout igual, com 'forja --version' e sem '--versao'; --ajuda aponta o ingles ou o portugues.
  - comando desconhecido (foo e --xyz) = exit 2 e a mensagem no stderr ou no stdout.
  - par ingles x portugues (explain/explicar, query/consultar, map/mapa, check --max-errors, ast --types, spec --card): mesmo exit e stdout igual byte a byte.
  - build --release --checks no e --checagem nao com o mesmo -o: exe com os mesmos bytes.
  - --debug-code frames,opt e lines,locals,format,timings,profile: mesmo exit; o .debug.txt e igual (so as linhas '##' quando ha tempo).
  - depois de '--' os argumentos chegam crus ao programa (run_args.fj).
  - forja.proj com output/product/depends constroi os mesmos produtos que saida/produto/depende.
  - FORJA_PROFILE_OUTPUT grava <base>.perfil.txt e vence FORJA_PERFIL_SAIDA.

Versao: 1.0.2
Changelog: 1.0.2 - os casos de 'run' usam uma copia propria do run_args.fj: o original e compartilhado pelas partes paralelas e dava falha transitoria (exit 2, exe em uso).
           1.0.1 - 0.48.0: exemplos renomeados para ingles.
           1.0.0 - 0.48.0: primeira versao (9 casos: versao, ajuda, comando desconhecido, pares, build --checks, --debug-code, run -- args, forja.proj e FORJA_PROFILE_OUTPUT).
Verificacao: python verificar_cli.py --forja <forja.exe>
"""

import os
import shutil
from pathlib import Path

from cli_casos_spec import RodarBytes
from verificar_cli import ConferirExecucao, ExemploOla, PastaAqui, Rodar

PROJETO = str(PastaAqui.parent / "consultar" / "proj")
ARQUIVO_RUN_ARGS = "run_args.fj"

# (argumentos em ingles, argumentos em portugues, exit esperado): o stdout de um tem de bater byte a byte com o do outro
PARES_BYTES = (
    (["explain", "E0301"], ["explicar", "E0301"], 0),
    (["explain", "--list", "--json"], ["explicar", "--lista", "--json"], 0),
    (["query", "symbols", PROJETO, "--json"], ["consultar", "simbolos", PROJETO, "--json"], 0),
    (["map", PROJETO, "--summary"], ["mapa", PROJETO, "--resumo"], 0),
    (["check", "--max-errors", "1", "multi_erros.fj"], ["check", "--max-erros", "1", "multi_erros.fj"], 1),
    (["ast", "--types", "--no-pos", "import_ast.fj"], ["ast", "--tipos", "--sem-pos", "import_ast.fj"], 0),
    (["spec", "--card", "--section", "cli"], ["spec", "--cartao", "--secao", "cli"], 0),
)

# (lista em ingles, lista em portugues, se o .debug.txt e inteiro): sem 'inteiro' o tempo muda, so as secoes '##' contam
PARES_DEBUG = (
    ("frames,opt", "quadros,otim", True),
    ("lines,locals,format,timings,profile", "linhas,locais,formato,tempos,perfil", False),
)


def CasoVersionEVersao(Forja, PastaSaidas):
    """a: --version e --versao: exit 0, stdout igual byte a byte, no formato 'forja X (Linguagem vY)'."""
    Ingles = RodarBytes(Forja, ["--version"])
    Portugues = RodarBytes(Forja, ["--versao"])
    Problemas = ConferirExecucao(Ingles, 0) + ConferirExecucao(Portugues, 0)
    if Ingles.stdout != Portugues.stdout:
        Problemas.append(f"--version difere de --versao: {Ingles.stdout[:60]!r} x {Portugues.stdout[:60]!r}")
    if not Ingles.stdout.startswith(b"forja ") or b"(Linguagem v" not in Ingles.stdout:
        Problemas.append(f"--version fora do formato 'forja X (Linguagem vY)': {Ingles.stdout[:60]!r}")
    return Problemas


def CasoAjudaIngles(Forja, PastaSaidas):
    """b: --help e -h: exit 0, stdout igual, com 'forja --version' e sem '--versao'; --ajuda: exit 0 e aponta o ingles ou o portugues."""
    Ajuda = Rodar(Forja, ["--help"])
    Curta = Rodar(Forja, ["-h"])
    Problemas = ConferirExecucao(Ajuda, 0) + ConferirExecucao(Curta, 0)
    if Ajuda.stdout != Curta.stdout:
        Problemas.append("--help difere de -h")
    if "forja --version" not in Ajuda.stdout or "--versao" in Ajuda.stdout:
        Problemas.append("--help sem 'forja --version' ou com '--versao'")
    Portugues = Rodar(Forja, ["--ajuda"])
    Problemas += ConferirExecucao(Portugues, 0)
    if "forja --versao" not in Portugues.stdout and "English: forja --help" not in Portugues.stdout:
        Problemas.append("--ajuda sem 'forja --versao' nem 'English: forja --help'")
    return Problemas


def CasoComandoDesconhecidoIngles(Forja, PastaSaidas):
    """c: foo e --xyz (comando desconhecido) = exit 2 e 'comando desconhecido' no stderr ou no stdout."""
    Problemas = []
    for Argumentos in (["foo"], ["--xyz"]):
        Rodada = Rodar(Forja, Argumentos)
        Problemas += [f"{Argumentos[0]}: {P}" for P in ConferirExecucao(Rodada, 2)]
        if "comando desconhecido" not in Rodada.stderr + Rodada.stdout:
            Problemas.append(f"{Argumentos[0]}: sem 'comando desconhecido': {Rodada.stderr.strip()[:80]!r}")
    return Problemas


def CasoParesIngles(Forja, PastaSaidas):
    """d: cada par ingles x portugues tem o exit esperado e o mesmo stdout, byte a byte."""
    Problemas = []
    for Ingles, Portugues, Codigo in PARES_BYTES:
        Rotulo = " ".join(Ingles)
        EmIngles = RodarBytes(Forja, Ingles)
        EmPortugues = RodarBytes(Forja, Portugues)
        Problemas += [f"{Rotulo}: {P}" for P in ConferirExecucao(EmIngles, Codigo)]
        if EmPortugues.returncode != EmIngles.returncode or EmPortugues.stdout != EmIngles.stdout:
            Problemas.append(f"{Rotulo} difere de {' '.join(Portugues)} (exit {EmIngles.returncode} x {EmPortugues.returncode}, {len(EmIngles.stdout)} x {len(EmPortugues.stdout)} bytes)")
    return Problemas


def CasoBuildChecksIngles(Forja, PastaSaidas):
    """e: build --release --checks no -o X e build --release --checagem nao -o X: exit 0 e os bytes do exe iguais."""
    Exe = PastaSaidas / "release_checks.exe"
    Ingles = Rodar(Forja, ["build", "--release", "--checks", "no", "-o", str(Exe), ARQUIVO_RUN_ARGS])
    Problemas = ConferirExecucao(Ingles, 0)
    if not Exe.exists():
        return Problemas + ["build --release --checks no nao gravou o exe"]
    BytesIngles = Exe.read_bytes()
    Portugues = Rodar(Forja, ["build", "--release", "--checagem", "nao", "-o", str(Exe), ARQUIVO_RUN_ARGS])
    Problemas += ConferirExecucao(Portugues, 0)
    if Exe.read_bytes() != BytesIngles:
        Problemas.append("exe de --checks no difere do exe de --checagem nao")
    return Problemas


def RodarDebug(Forja, Opcao, Saida):
    """build --debug-code <Opcao> do 01_hello para Saida; devolve (Problemas, texto do .debug.txt ou '')."""
    Rodada = Rodar(Forja, ["build", "--debug-code", Opcao, str(ExemploOla), "-o", str(Saida)])
    Problemas = ConferirExecucao(Rodada, 0)
    Debug = Path(str(Saida) + ".debug.txt")
    if not Debug.exists():
        return Problemas + [f"--debug-code {Opcao} nao gravou o .debug.txt"], ""
    return Problemas, Debug.read_text(encoding="utf-8")


def SecoesDoDebug(Texto):
    """As linhas de secao '##' do .debug.txt: o que nao muda quando o tempo muda."""
    return [Linha for Linha in Texto.splitlines() if Linha.startswith("##")]


def CasoDebugCodeIngles(Forja, PastaSaidas):
    """f: --debug-code frames,opt e lines,locals,format,timings,profile: mesmo exit e o .debug.txt igual ao da lista em portugues (as secoes '##' quando ha tempo)."""
    Problemas = []
    for Numero, (Ingles, Portugues, Inteiro) in enumerate(PARES_DEBUG):
        Saida = PastaSaidas / f"debug_{Numero}.exe"
        ProblemasIngles, TextoIngles = RodarDebug(Forja, Ingles, Saida)
        ProblemasPortugues, TextoPortugues = RodarDebug(Forja, Portugues, Saida)
        Problemas += ProblemasIngles + ProblemasPortugues
        if not TextoIngles or not TextoPortugues:
            continue  # o problema de falta do .debug.txt ja esta na lista
        if Inteiro:
            Iguais = TextoIngles == TextoPortugues
        else:
            Iguais = bool(SecoesDoDebug(TextoIngles)) and SecoesDoDebug(TextoIngles) == SecoesDoDebug(TextoPortugues)
        if not Iguais:
            Problemas.append(f"--debug-code {Ingles} difere de {Portugues} ({'conteudo' if Inteiro else 'secoes ##'})")
    return Problemas


def CopiarRunArgs(PastaSaidas, Nome):
    """Copia o run_args.fj para PastaSaidas/Nome e devolve o caminho: cada caso compila o proprio fonte."""
    Destino = PastaSaidas / Nome
    shutil.copyfile(PastaAqui / ARQUIVO_RUN_ARGS, Destino)
    return str(Destino)


def CasoRunArgsIngles(Forja, PastaSaidas):
    """g: run <fonte> -- --mode symbols: '--mode' e 'symbols' chegam crus ao programa (2 argumentos, sem traduzir)."""
    Rodada = Rodar(Forja, ["run", CopiarRunArgs(PastaSaidas, "args_ingles.fj"), "--", "--mode", "symbols"])
    Problemas = ConferirExecucao(Rodada, 0)
    if Rodada.stdout.splitlines() != ["2", "[--mode]", "[symbols]"]:
        Problemas.append(f"stdout {Rodada.stdout.splitlines()!r}, esperado ['2', '[--mode]', '[symbols]']")
    return Problemas


def CasoProjetoIngles(Forja, PastaSaidas):
    """h: forja.proj com output/product/depends constroi os mesmos produtos que saida/produto/depende (exit 0, bin com a.exe e b.exe)."""
    Problemas = []
    Versoes = (("pt", "--projeto", ("saida", "produto", "depende")), ("en", "--project", ("output", "product", "depends")))
    Produtos = {}
    for Lingua, Flag, (Saida, Produto, Depende) in Versoes:
        Pasta = PastaSaidas / f"projeto_{Lingua}"
        Pasta.mkdir()
        (Pasta / "a.fj").write_text("function main() {\n    print(1);\n}\n", encoding="utf-8", newline="\n")
        (Pasta / "b.fj").write_text("function main() {\n    print(1);\n}\n", encoding="utf-8", newline="\n")
        Manifesto = Pasta / "forja.proj"
        Manifesto.write_text(f"{Saida} = bin\n{Produto} a exe a.fj\n{Produto} b exe b.fj {Depende} a\n", encoding="utf-8", newline="\n")
        Rodada = Rodar(Forja, ["build", Flag, str(Manifesto)])
        Problemas += [f"{Lingua}: {P}" for P in ConferirExecucao(Rodada, 0)]
        Produtos[Lingua] = sorted(Arquivo.name for Arquivo in (Pasta / "bin").glob("*.exe")) if (Pasta / "bin").is_dir() else []
    if Produtos.get("en") != ["a.exe", "b.exe"] or Produtos.get("pt") != Produtos.get("en"):
        Problemas.append(f"produtos do forja.proj: pt {Produtos.get('pt')!r}, en {Produtos.get('en')!r}, esperado ['a.exe', 'b.exe']")
    return Problemas


def CasoProfileOutputIngles(Forja, PastaSaidas):
    """i: FORJA_PROFILE_OUTPUT=<base> grava <base>.perfil.txt; com FORJA_PERFIL_SAIDA junto, vale FORJA_PROFILE_OUTPUT."""
    Problemas = []
    Base = PastaSaidas / "perfil_ingles"
    Ambiente = {**os.environ, "FORJA_PROFILE_OUTPUT": str(Base)}
    Ambiente.pop("FORJA_PERFIL_SAIDA", None)
    Fonte = CopiarRunArgs(PastaSaidas, "args_perfil.fj")
    Rodada = Rodar(Forja, ["run", "--profile", Fonte], Ambiente=Ambiente)
    Problemas += ConferirExecucao(Rodada, 0)
    if not Path(str(Base) + ".perfil.txt").exists():
        Problemas.append("FORJA_PROFILE_OUTPUT nao gravou <base>.perfil.txt")
    Vence = PastaSaidas / "perfil_vence"
    Perde = PastaSaidas / "perfil_perde"
    Ambiente = {**os.environ, "FORJA_PROFILE_OUTPUT": str(Vence), "FORJA_PERFIL_SAIDA": str(Perde)}
    Rodada = Rodar(Forja, ["run", "--profile", Fonte], Ambiente=Ambiente)
    Problemas += ConferirExecucao(Rodada, 0)
    if not Path(str(Vence) + ".perfil.txt").exists() or Path(str(Perde) + ".perfil.txt").exists():
        Problemas.append("com FORJA_PROFILE_OUTPUT e FORJA_PERFIL_SAIDA, nao valeu so a FORJA_PROFILE_OUTPUT")
    return Problemas
