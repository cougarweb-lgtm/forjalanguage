"""Casos de cli do E0110 (forma de outra linguagem, IA1-L1).

Importado pelo motor verificar_cli.py; as funcoes comuns vem de la.

Regras:
  - a mesma fixture de idioma da o mesmo E0110 (codigo, linha, coluna) no check e no build x64 (M-D5): o idioma e recusado antes de qualquer backend.
  - `forja corrigir --aplicar` troca '&&' por 'and' numa copia e o check do resultado sai 0.
  - explicar E0110 e spec E0110 (secao formato) existem; o ';' e os demais idiomas de tests\\sintaxe\\err_E0110_* tem 1a linha E0110.

Versao: 1.5.0
Changelog: 1.4.0 - F6 (sintaxe v2 padrao): 'a ^ b' e XOR valido na v2 (caso O0 P13 vira check 0 de u32 + 'a or b' = E0110 com '||'); fixtures do caso em v2 (function, var/const, ';'); o caso nao depende mais de err_E0110_xor_circunflexo.fj (nao estava em tests\sintaxe).
           1.3.0 - texto sem f com {nome} de local: CasoIdiomaTextoSemFAplica (corrigir --aplicar poe o f e o run imprime).
           1.2.0 - 0.21.0 F3: o build do E0110 roda so no x64 (a perna --backend c saiu).
           1.5.0 - F6: o caso de deref usa as formas v2 (p.campo, pm[i], *pn + 1; *x sobre int = E0306), no lugar do texto da spec v1 (p^, x^).
           1.1.0 - O0 P13: CasoIdiomaXorSoComOperando ('a ^ b' = E0110 com '~'; p^.campo, pm^[i], pn^ + 1 e x^ sozinho como antes).
           1.0.0 - IA1-L1: primeira versao (3 casos).
Verificacao: python verificar_cli.py --forja <forja.exe>
"""

import json
import shutil

from verificar_cli import ConferirExecucao, LinhaJson, PastaAqui, Rodar

SINTAXE = PastaAqui.parent / "sintaxe"


def PrimeiroDiagnostico(Texto):
    for Linha in Texto.splitlines():
        try:
            Dados = json.loads(Linha)
        except json.JSONDecodeError:
            continue
        if isinstance(Dados, dict) and "codigo" in Dados:
            return Dados
    return None


def CasoIdiomaMesmoDiagnosticoNosBackends(Forja, PastaSaidas):
    """E0110 de 'and' (v2 usa &&): check e build x64 dao o mesmo E0110 (linha, coluna) e a correcao '&&'; exit 1 nos dois."""
    Fonte = PastaSaidas / "idioma_e_logico.fj"
    Fonte.write_text("function main() {\n    const a = true;\n    const b = false;\n    if (a and b) {\n        print(1);\n    }\n}\n", encoding="utf-8", newline="\n")
    Check = Rodar(Forja, ["check", str(Fonte)])
    Problemas = ConferirExecucao(Check, 1)
    Base = PrimeiroDiagnostico(Check.stdout)
    if Base is None or Base["codigo"] != "E0110" or [E.get("novo") for E in Base.get("correcao", [])] != ["&&"] or Base.get("confianca") != "certa":
        return Problemas + [f"check: sem E0110 com correcao certa '&&': {Check.stdout[:200]!r}"]
    for Backend in ("x64",):
        Saida = PastaSaidas / f"idioma_{Backend}.exe"
        Rodada = Rodar(Forja, ["build", "--backend", Backend, Fonte, "-o", str(Saida)])
        Problemas += [f"build {Backend}: {P}" for P in ConferirExecucao(Rodada, 1)]
        Dados = PrimeiroDiagnostico(Rodada.stdout + Rodada.stderr)
        if Dados is None or [Dados.get(C) for C in ("codigo", "linha", "coluna")] != [Base[C] for C in ("codigo", "linha", "coluna")]:
            Problemas.append(f"build {Backend}: diagnostico diferente do check: {Dados!r:.200}")
        if Saida.exists():
            Problemas.append(f"build {Backend} gerou {Saida.name} apesar do E0110")
    return Problemas


def CasoIdiomaCorrigirAplica(Forja, PastaSaidas):
    """forja corrigir --aplicar numa copia com 'and' troca 'and' por '&&' e o check do resultado sai 0; sem --aplicar nada e gravado."""
    Copia = PastaSaidas / "idioma_corrigir.fj"
    Copia.write_text("function main() {\n    const a = true;\n    const b = false;\n    if (a and b) {\n        print(1);\n    }\n}\n", encoding="utf-8", newline="\n")
    Original = Copia.read_bytes()
    Problemas = ConferirExecucao(Rodar(Forja, ["corrigir", str(Copia)]), 0)
    if Copia.read_bytes() != Original:
        Problemas.append("corrigir sem --aplicar gravou o arquivo")
    Problemas += [f"corrigir --aplicar: {P}" for P in ConferirExecucao(Rodar(Forja, ["corrigir", str(Copia), "--aplicar"]), 0)]
    Texto = Copia.read_text(encoding="utf-8")
    if "and" in Texto or "&&" not in Texto:
        Problemas.append(f"corrigir --aplicar nao trocou 'and' por '&&': {Texto!r:.200}")
    Problemas += [f"check depois do corrigir: {P}" for P in ConferirExecucao(Rodar(Forja, ["check", str(Copia)]), 0)]
    return Problemas


def CasoIdiomaTextoSemFAplica(Forja, PastaSaidas):
    """print("ola {nome}") sem f e nome de local: E0110 com a correcao certa; corrigir --aplicar poe o f, o check sai 0 e o run imprime "ola ana"."""
    Copia = PastaSaidas / "idioma_texto_sem_f.fj"
    Copia.write_text('function main() {\n    const nome = "ana";\n    print("ola {nome}");\n}\n', encoding="utf-8", newline="\n")
    Check = Rodar(Forja, ["check", str(Copia)])
    Problemas = ConferirExecucao(Check, 1)
    Dados = PrimeiroDiagnostico(Check.stdout)
    if Dados is None or Dados["codigo"] != "E0110" or [E.get("novo") for E in Dados.get("correcao", [])] != ["f"] or Dados.get("confianca") != "certa":
        Problemas.append(f"check: sem E0110 com correcao certa 'f': {Check.stdout[:200]!r}")
    Problemas += [f"corrigir --aplicar: {P}" for P in ConferirExecucao(Rodar(Forja, ["corrigir", str(Copia), "--aplicar"]), 0)]
    if 'print(f"ola {nome}")' not in Copia.read_text(encoding="utf-8"):
        Problemas.append("corrigir --aplicar nao pos o f antes das aspas")
    Problemas += [f"run: {P}" for P in ConferirExecucao(Rodar(Forja, ["run", str(Copia)]), 0, UltimaEsperada="ola ana")]
    return Problemas


def CasoIdiomaXorSoComOperando(Forja, PastaSaidas):
    """O0 P13 (v2): 'a ^ b' e XOR valido (check 0); 'a or b' = E0110 com a troca por '||'; p.campo, pm[i] e *pn + 1 seguem como acesso/deref (check exit 0) e '*x' sobre valor que nao e ponteiro segue E0306."""
    Xor = PastaSaidas / "xor_v2.fj"
    Xor.write_text("function main() {\n    const u32 a = 1;\n    const u32 b = 2;\n    const c = a ^ b;\n    print(c);\n}\n", encoding="utf-8", newline="\n")
    Problemas = ConferirExecucao(Rodar(Forja, ["check", str(Xor)]), 0)
    Positivo = PastaSaidas / "ou_php.fj"
    Positivo.write_text("function main() {\n    const a = true;\n    const b = false;\n    if (a or b) {\n        print(1);\n    }\n}\n", encoding="utf-8", newline="\n")
    Rodada = Rodar(Forja, ["check", str(Positivo)])
    Problemas += ConferirExecucao(Rodada, 1)
    Dados = PrimeiroDiagnostico(Rodada.stdout)
    if Dados is None or Dados["codigo"] != "E0110" or [E.get("novo") for E in Dados.get("correcao", [])] != ["||"] or "or nao existe" not in Dados.get("causa", ""):
        Problemas.append(f"a or b: sem E0110 com a troca por '||': {Rodada.stdout[:200]!r}")
    Negativo = PastaSaidas / "xor_deref.fj"
    Negativo.write_text("struct P {\n    int v = 1;\n}\nfunction main() {\n    var q = P{};\n    const p = &q;\n    const a = p.v;\n    [2]int m = {1, 2};\n    const pm = &m;\n"
                        "    const c = pm[1];\n    var n = 4;\n    const pn = &n;\n    const d = *pn + 1;\n    print(a + c + d);\n}\n", encoding="utf-8", newline="\n")
    Problemas += [f"p.campo, pm[i], *pn + 1: {P}" for P in ConferirExecucao(Rodar(Forja, ["check", str(Negativo)]), 0)]
    Sozinho = PastaSaidas / "xor_sozinho.fj"
    Sozinho.write_text("function main() {\n    var x = 1;\n    var y = *x;\n}\n", encoding="utf-8", newline="\n")
    Rodada = Rodar(Forja, ["check", str(Sozinho)])
    Dados = PrimeiroDiagnostico(Rodada.stdout)
    if Dados is None or Dados["codigo"] != "E0306":
        Problemas.append(f"*x sobre valor que nao e ponteiro deixou de ser E0306: {Rodada.stdout[:200]!r}")
    return Problemas


def CasoIdiomaCatalogoESpec(Forja, PastaSaidas):
    """explicar E0110 e spec E0110 (secao formato); todo err_E0110_* de tests\\sintaxe tem 1o diagnostico E0110 (a linha esperada vem do .esperado.jsonl)."""
    Explicar = LinhaJson(Rodar(Forja, ["explicar", "E0110"]).stdout)
    Problemas = []
    if Explicar is None or Explicar.get("codigo") != "E0110" or "outra linguagem" not in Explicar.get("explicacao", ""):
        Problemas.append(f"explicar E0110: {Explicar!r:.200}")
    Spec = Rodar(Forja, ["spec", "E0110"])
    Problemas += [f"spec E0110: {P}" for P in ConferirExecucao(Spec, 0)]
    if not Spec.stdout.startswith("formato: ") or "E0110" not in Spec.stdout:
        Problemas.append(f"spec E0110 nao traz a secao formato: {Spec.stdout[:100]!r}")
    Fixtures = sorted(SINTAXE.glob("err_E0110_*.fj"))
    if len(Fixtures) < 14:
        Problemas.append(f"so {len(Fixtures)} fixtures err_E0110_* (minimo 14)")
    for Fixture in Fixtures:
        Esperado = json.loads(Fixture.with_suffix(".esperado.jsonl").read_text(encoding="utf-8").splitlines()[0])
        Dados = PrimeiroDiagnostico(Rodar(Forja, ["check", str(Fixture)]).stdout)
        if Dados is None or (Dados["codigo"], Dados["linha"], Dados["coluna"]) != (Esperado["codigo"], Esperado["linha"], Esperado["coluna"]):
            Problemas.append(f"{Fixture.name}: {Dados and (Dados['codigo'], Dados['linha'], Dados['coluna'])} != {Esperado}")
    return Problemas
