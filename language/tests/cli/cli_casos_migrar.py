"""Casos de cli do forja migrar (IA1-L3d1): dry-run sem gravar, --aplicar com idempotencia, arquivo com erro (nao_analisado) e usos errados.

Importado pelo motor verificar_cli.py; a prova ampla (uma fixture por classe da tabela, CRLF, BOM, pasta, colisao) mora em benchmark\\ia_first\\verificar_migrar.py; aqui ficam os
casos curtos do motor, numa copia temporaria das fixtures de benchmark\\ia_first\\fixtures_migrar.

Regras:
  - sem --aplicar (--dry-run e o padrao): 1 documento JSON ({arquivos, total_trocas, arquivos_alterados, linhas_iguais}) e 0 arquivo gravado; 2 execucoes = bytes iguais;
  - com --aplicar: o arquivo fica igual ao .novo.fj, o `forja check` dele sai 0 e a 2a passada acha 0 trocas;
  - arquivo com erro: estado nao_analisado, diagnostico com o codigo, exit 1 e o arquivo intacto;
  - uso errado (sem entrada, --prova, que nao existe, --dry-run com --aplicar, entrada inexistente) = exit 2;
  - --comentarios (L3d2): codigo Forja em `//` migra junto do codigo, prosa vai para revisao_comentario sem edicao.

Versao: 1.3.0
Changelog: 1.3.0 - F6 (sintaxe v2 padrao): a prosa de comentario_prosa.fj e comparada com a conversao v2 pura dela (ProsaConvertidaV2); o `proc` do arquivo vira `function` e o resto segue. 1.2.0 - F2: CasoMigrarSintaxe (forja migrar --sintaxe v2|v1: dry-run, --aplicar e volta, ja na sintaxe, nao convertivel, valor invalido). 1.1.3 -D-G3-L2a: CasoMigrarAplica espera 19 trocas (a fixture modulo_file ganhou o case FileError.locked do switch exaustivo). 1.1.2 - B01e2: CasoMigrarAplica espera 12 trocas (a fixture modulo_file ganhou o alloc = heap do read_all).
  1.1.1 - E4: FIXTURES aponta para benchmark\\ia_first (pasta movida).
  1.1.0 - IA1-L3d2: CasoMigrarComentarios; --comentarios sai da lista de usos errados.
  1.0.0 - IA1-L3d1: primeira versao (3 casos).
Verificacao: python verificar_cli.py --forja <forja.exe>
"""

import json
import shutil
import tempfile
from pathlib import Path

from verificar_cli import ConferirExecucao, PastaAqui, Rodar

FIXTURES = PastaAqui.parent.parent / "benchmark" / "ia_first" / "fixtures_migrar"


def Copia(*Nomes):
    """Pasta temporaria com as fixtures de entrada pedidas."""
    Pasta = Path(tempfile.mkdtemp(prefix="cli_migrar_"))
    for Nome in Nomes:
        shutil.copyfile(FIXTURES / f"{Nome}.fj", Pasta / f"{Nome}.fj")
    return Pasta


def DocumentoDe(Rodada, Problemas):
    try:
        return json.loads(Rodada.stdout)
    except json.JSONDecodeError:
        Problemas.append(f"stdout nao e um documento JSON: {Rodada.stdout[:100]!r}")
        return None


def CasoMigrarDryRun(Forja, PastaSaidas):
    Problemas = []
    Pasta = Copia("rotulo_alloc")
    try:
        Antes = (Pasta / "rotulo_alloc.fj").read_bytes()
        Primeira = Rodar(Forja, ["migrar", str(Pasta / "rotulo_alloc.fj")])
        Segunda = Rodar(Forja, ["migrar", "--dry-run", "--json", str(Pasta / "rotulo_alloc.fj")])
        Problemas += ConferirExecucao(Primeira, 0)
        Doc = DocumentoDe(Primeira, Problemas)
        if Doc is not None and (Doc["total_trocas"] != 5 or Doc["arquivos_alterados"] != 0 or not Doc["linhas_iguais"] or Doc["arquivos"][0]["estado"] != "ok"):
            Problemas.append(f"dry-run fora do esperado: {Doc['total_trocas']} trocas, {Doc['arquivos_alterados']} alterados, estado {Doc['arquivos'][0]['estado']}")
        if Primeira.stdout != Segunda.stdout:
            Problemas.append("--dry-run explicito deveria dar os mesmos bytes do padrao")
        if (Pasta / "rotulo_alloc.fj").read_bytes() != Antes:
            Problemas.append("o dry-run gravou")
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Problemas


def CasoMigrarAplica(Forja, PastaSaidas):
    Problemas = []
    Pasta = Copia("modulo_file", "misto")
    try:
        Rodada = Rodar(Forja, ["migrar", "--aplicar", str(Pasta)])
        Problemas += ConferirExecucao(Rodada, 0)
        Doc = DocumentoDe(Rodada, Problemas)
        if Doc is not None and (Doc["arquivos_alterados"] != 2 or Doc["total_trocas"] != 19):
            Problemas.append(f"--aplicar: {Doc['arquivos_alterados']} alterados e {Doc['total_trocas']} trocas, esperado 2 e 19")
        for Nome in ("modulo_file", "misto"):
            if (Pasta / f"{Nome}.fj").read_bytes() != (FIXTURES / f"{Nome}.novo.fj").read_bytes():
                Problemas.append(f"{Nome}.fj migrado difere do .novo.fj")
            Problemas += [f"check de {Nome}: {P}" for P in ConferirExecucao(Rodar(Forja, ["check", str(Pasta / f"{Nome}.fj")]), 0)]
        Segunda = DocumentoDe(Rodar(Forja, ["migrar", str(Pasta)]), Problemas)
        if Segunda is not None and Segunda["total_trocas"] != 0:
            Problemas.append("a 2a passada achou trocas (nao e idempotente)")
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Problemas


def CasoMigrarNaoAnalisadoEUsoErrado(Forja, PastaSaidas):
    Problemas = []
    Pasta = Copia("erro_com_forma_antiga")
    try:
        Arquivo = Pasta / "erro_com_forma_antiga.fj"
        Antes = Arquivo.read_bytes()
        Rodada = Rodar(Forja, ["migrar", "--aplicar", str(Arquivo)])
        Problemas += ConferirExecucao(Rodada, 1)
        Doc = DocumentoDe(Rodada, Problemas)
        if Doc is not None and (Doc["arquivos"][0]["estado"] != "nao_analisado" or Doc["arquivos"][0]["diagnostico"] != "E0301" or Doc["arquivos_alterados"] != 0):
            Problemas.append(f"arquivo com erro fora do esperado: {Doc['arquivos'][0]}")
        if Arquivo.read_bytes() != Antes:
            Problemas.append("o arquivo com erro foi editado")
        for Argumentos in ([], ["--prova", "forja.exe", str(Arquivo)], ["--dry-run", "--aplicar", str(Arquivo)], [str(Pasta / "nao_existe.fj")]):
            Problemas += [f"migrar {' '.join(Argumentos)}: {P}" for P in ConferirExecucao(Rodar(Forja, ["migrar"] + Argumentos), 2)]
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Problemas


def ProsaConvertidaV2(Forja, Prosa, Problemas):
    """Esperado da prosa (F6, v2 padrao): a conversao v2 pura (migrar --sintaxe v2 --aplicar) numa copia; o `proc` do arquivo vira `function`, o resto segue."""
    Pasta = Path(tempfile.mkdtemp(prefix="cli_migrar_prosa_"))
    try:
        Arquivo = Pasta / "comentario_prosa.fj"
        Arquivo.write_bytes(Prosa)
        Problemas.extend(f"migrar --sintaxe v2 da prosa: {P}" for P in ConferirExecucao(Rodar(Forja, ["migrar", "--sintaxe", "v2", "--aplicar", str(Arquivo)]), 0))
        return Arquivo.read_bytes()
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)


def CasoMigrarComentarios(Forja, PastaSaidas):
    """IA1-L3d2: --comentarios reescreve o codigo Forja dentro de `//` (igual ao .novo.fj, 17 trocas, check 0, 2a passada 0) e a prosa vai para revisao_comentario sem edicao."""
    Problemas = []
    Pasta = Copia("comentario_codigo", "comentario_prosa")
    try:
        Prosa = (Pasta / "comentario_prosa.fj").read_bytes()
        Sem = DocumentoDe(Rodar(Forja, ["migrar", str(Pasta / "comentario_codigo.fj")]), Problemas)
        if Sem is not None and (Sem["total_trocas"] != 3 or "comentarios_revisao" in Sem):
            Problemas.append(f"sem --comentarios: {Sem['total_trocas']} trocas (esperado 3) ou campos de comentario presentes")
        Rodada = Rodar(Forja, ["migrar", "--comentarios", "--aplicar", str(Pasta)])
        Problemas += ConferirExecucao(Rodada, 0)
        Doc = DocumentoDe(Rodada, Problemas)
        if Doc is not None and (Doc["total_trocas"] != 17 or Doc["comentarios_reescritos"] != 14 or Doc["comentarios_revisao"] != 7):
            Problemas.append(f"--comentarios: {Doc['total_trocas']} trocas, {Doc['comentarios_reescritos']} reescritos, {Doc['comentarios_revisao']} revisoes (esperado 17, 14 e 7)")
        if (Pasta / "comentario_codigo.fj").read_bytes() != (FIXTURES / "comentario_codigo.novo.fj").read_bytes():
            Problemas.append("comentario_codigo.fj migrado difere do .novo.fj")
        if (Pasta / "comentario_prosa.fj").read_bytes() != ProsaConvertidaV2(Forja, Prosa, Problemas):
            Problemas.append("a prosa foi editada fora da conversao v2 do codigo")
        Problemas += [f"check: {P}" for P in ConferirExecucao(Rodar(Forja, ["check", str(Pasta / "comentario_codigo.fj")]), 0)]
        Segunda = DocumentoDe(Rodar(Forja, ["migrar", "--comentarios", str(Pasta / "comentario_codigo.fj")]), Problemas)
        if Segunda is not None and Segunda["total_trocas"] != 0:
            Problemas.append("a 2a passada achou trocas (nao e idempotente)")
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Problemas


V1_SINTAXE = "proc main() {\n    let a = 3\n    if a > 1 {\n        print(a)\n    }\n}\n"
V1_NAO_CONVERTIVEL = "proc main() {\n    let = = 1\n}\n"


def CasoMigrarSintaxe(Forja, PastaSaidas):
    """F2 (--syntax): dry-run nao grava; --aplicar grava com a marca v2 e a volta devolve os bytes; v2 de novo = ja_na_sintaxe (exit 0); nao convertivel = exit 1 e intacto; valor invalido = exit 2; forma em ingles e em portugues dao o mesmo documento."""
    Problemas = []
    Pasta = Path(tempfile.mkdtemp(prefix="cli_migrar_sintaxe_"))
    try:
        Arquivo = Pasta / "a.fj"
        Arquivo.write_text(V1_SINTAXE, encoding="utf-8", newline="\n")
        Antes = Arquivo.read_bytes()
        Seco = Rodar(Forja, ["migrar", "--sintaxe", "v2", str(Arquivo)])
        Problemas += ConferirExecucao(Seco, 0)
        if Arquivo.read_bytes() != Antes:
            Problemas.append("--sintaxe sem --aplicar gravou o arquivo (dry-run)")
        Doc = DocumentoDe(Seco, Problemas)
        if Doc is not None and Doc["arquivos"][0]["estado"] != "convertido":
            Problemas.append(f"dry-run deveria dar convertido, deu {Doc['arquivos'][0]['estado']}")
        Ingles = Rodar(Forja, ["migrate", "--syntax", "v2", str(Arquivo)])
        if Ingles.stdout != Seco.stdout:
            Problemas.append("migrate --syntax v2 deu documento diferente de migrar --sintaxe v2")
        Aplicado = Rodar(Forja, ["migrar", "--sintaxe", "v2", "--aplicar", str(Arquivo)])
        Problemas += ConferirExecucao(Aplicado, 0)
        if not Arquivo.read_bytes().startswith(b"/* forja v2 */"):
            Problemas.append("--aplicar nao pos a marca /* forja v2 */ no byte 0")
        Ja = Rodar(Forja, ["migrar", "--sintaxe", "v2", "--json", str(Arquivo)])
        Problemas += ConferirExecucao(Ja, 0)
        Doc = DocumentoDe(Ja, Problemas)
        if Doc is not None and Doc["arquivos"][0]["estado"] != "ja_na_sintaxe":
            Problemas.append(f"arquivo ja na sintaxe deveria dar ja_na_sintaxe, deu {Doc['arquivos'][0]['estado']}")
        Volta = Rodar(Forja, ["migrar", "--sintaxe", "v1", "--aplicar", str(Arquivo)])
        Problemas += ConferirExecucao(Volta, 0)
        if Arquivo.read_bytes() != Antes:
            Problemas.append("a volta (--syntax v1) nao devolveu os bytes originais")
        Quebrado = Pasta / "quebrado.fj"
        Quebrado.write_text(V1_NAO_CONVERTIVEL, encoding="utf-8", newline="\n")
        Ruim = Rodar(Forja, ["migrar", "--sintaxe", "v2", "--aplicar", str(Quebrado)])
        Problemas += ConferirExecucao(Ruim, 1)
        Doc = DocumentoDe(Ruim, Problemas)
        if Doc is not None and Doc["arquivos"][0]["estado"] != "nao_convertivel":
            Problemas.append(f"arquivo nao convertivel deveria dar nao_convertivel, deu {Doc['arquivos'][0]['estado']}")
        if Quebrado.read_text(encoding="utf-8") != V1_NAO_CONVERTIVEL:
            Problemas.append("o arquivo nao convertivel foi editado")
        for Argumentos in (["--sintaxe", "v3", str(Arquivo)], ["--sintaxe", str(Arquivo)]):
            Problemas += [f"migrar {' '.join(Argumentos)}: {P}" for P in ConferirExecucao(Rodar(Forja, ["migrar"] + Argumentos), 2)]
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Problemas


def CasoMigrarEscapeTexto(Forja, PastaSaidas):
    """F5: barra que nao forma escape valido em texto vira barra dobrada: 1o --aplicar = .novo.fj, check 0, valor impresso igual, 2a passada 0 trocas."""
    Problemas = []
    Pasta = Copia("escape_texto")
    try:
        Arquivo = Pasta / "escape_texto.fj"
        Rodada = Rodar(Forja, ["migrar", "--aplicar", str(Arquivo)])
        Problemas += ConferirExecucao(Rodada, 0)
        Doc = DocumentoDe(Rodada, Problemas)
        if Doc is not None and (Doc["total_trocas"] != 2 or Doc["arquivos_alterados"] != 1):
            Problemas.append(f"--aplicar: {Doc['total_trocas']} trocas e {Doc['arquivos_alterados']} alterados, esperado 2 e 1")
        if Arquivo.read_bytes() != (FIXTURES / "escape_texto.novo.fj").read_bytes():
            Problemas.append("escape_texto.fj migrado difere do .novo.fj")
        Problemas += [f"check: {P}" for P in ConferirExecucao(Rodar(Forja, ["check", str(Arquivo)]), 0)]
        Impresso = Rodar(Forja, ["run", str(Arquivo)])
        Problemas += [f"run: {P}" for P in ConferirExecucao(Impresso, 0)]
        if Impresso.stdout.replace("\r\n", "\n") != "C:\\pasta\ndir\\qual\n":
            Problemas.append(f"valor impresso mudou: {Impresso.stdout!r}")
        Segunda = DocumentoDe(Rodar(Forja, ["migrar", str(Arquivo)]), Problemas)
        if Segunda is not None and Segunda["total_trocas"] != 0:
            Problemas.append("a 2a passada achou trocas (nao e idempotente)")
    finally:
        shutil.rmtree(Pasta, ignore_errors=True)
    return Problemas
