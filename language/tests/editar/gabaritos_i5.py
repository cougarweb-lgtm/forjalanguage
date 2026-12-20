"""gabaritos_i5.py -- o oraculo ESCRITO A MAO da bateria do P-IA1-I5 (tests\\editar\\verificar_editar_i5.py).

Nao saiu da saida do forja: cada entrada diz, lendo o fonte da fixture, o que o arquivo tem de ter depois da operacao. Forma: {arquivo: [(trecho antigo, trecho novo), ...]}; o verificador aplica os
pares em ordem sobre o texto da fixture (cada trecho antigo tem de aparecer UMA vez, senao o gabarito e que esta errado) e compara o RESULTADO inteiro, byte a byte, com o arquivo que o forja gravou.
Arquivo que nao esta na entrada tem de ficar intacto.
Fixtures: tests\\editar\\proj (main, geo/vetor, geo/forma, util/conta) e tests\\editar\\proj2 (main, calc/aritmetica, calc/formas, util/texto).
Versao: 1.1.0
Changelog: 1.1.0 - F6: trechos na sintaxe v2 (as fixtures foram convertidas); mesmas 50 operacoes. 1.0.0 - P-IA1-I5: primeira versao (10 renomear e 10 trocar da fixture proj; 10 inserir, 10 remover e 10 mover da fixture proj2).
Verificacao: python verificar_editar_i5.py --selftest
"""

# ---------------------------------------------------------------- proj: renomear (10) e trocar (10)

MAIN = "main.fj"
VETOR = "geo/vetor.fj"
FORMA = "geo/forma.fj"
CONTA = "util/conta.fj"

PROJ_RENOMEAR = {
    "geo/vetor:somar_vetor -> juntar_vetores": {
        VETOR: [("pub function somar_vetor(Vetor a, Vetor b): Vetor {", "pub function juntar_vetores(Vetor a, Vetor b): Vetor {")],
        MAIN: [("    const soma = vet.somar_vetor(a, b: b);\n", "    const soma = vet.juntar_vetores(a, b: b);\n")],
    },
    "comprimento_quadrado -> norma_quadrada": {
        VETOR: [("pub function comprimento_quadrado(Vetor v)", "pub function norma_quadrada(Vetor v)")],
        MAIN: [('    print(f"{vet.comprimento_quadrado(soma)}");\n', '    print(f"{vet.norma_quadrada(soma)}");\n')],
    },
    "Vetor -> Vec2": {
        VETOR: [("pub struct Vetor {", "pub struct Vec2 {"),
                ("pub function somar_vetor(Vetor a, Vetor b): Vetor {", "pub function somar_vetor(Vec2 a, Vec2 b): Vec2 {"),
                ("    return Vetor{ex: a.ex + b.ex, ey: a.ey + b.ey};", "    return Vec2{ex: a.ex + b.ex, ey: a.ey + b.ey};"),
                ("pub function comprimento_quadrado(Vetor v): f32 {", "pub function comprimento_quadrado(Vec2 v): f32 {")],
        FORMA: [("    vet.Vetor centro;\n", "    vet.Vec2 centro;\n")],
        MAIN: [("    const a = vet.Vetor{ex: 1.5, ey: 2.0};\n", "    const a = vet.Vec2{ex: 1.5, ey: 2.0};\n"), ("    const b = vet.Vetor{ex: 0.5, ey: 1.0};\n", "    const b = vet.Vec2{ex: 0.5, ey: 1.0};\n")],
    },
    "Vetor.ex -> px": {
        VETOR: [("    f32 ex = 0.0;\n", "    f32 px = 0.0;\n"),
                ("    return Vetor{ex: a.ex + b.ex, ey: a.ey + b.ey};", "    return Vetor{px: a.px + b.px, ey: a.ey + b.ey};"),
                ("    return v.ex * v.ex + v.ey * v.ey;", "    return v.px * v.px + v.ey * v.ey;")],
        FORMA: [("    const extra = f.centro.ex as i32;\n", "    const extra = f.centro.px as i32;\n")],
        MAIN: [("    const a = vet.Vetor{ex: 1.5, ey: 2.0};\n", "    const a = vet.Vetor{px: 1.5, ey: 2.0};\n"), ("    const b = vet.Vetor{ex: 0.5, ey: 1.0};\n", "    const b = vet.Vetor{px: 0.5, ey: 1.0};\n")],
    },
    "ESCALA -> FATOR": {
        VETOR: [("pub const i32 ESCALA = 3;", "pub const i32 FATOR = 3;")],
        MAIN: [("    const escalado = ct.dobro(vet.ESCALA);\n", "    const escalado = ct.dobro(vet.FATOR);\n")],
    },
    "Tipo.quadrado -> retangulo": {
        FORMA: [("pub enum Tipo { circulo, quadrado, linha }", "pub enum Tipo { circulo, retangulo, linha }"), ("    if (f.tipo == Tipo.quadrado) {\n", "    if (f.tipo == Tipo.retangulo) {\n")],
        MAIN: [("tipo: fm.Tipo.quadrado,", "tipo: fm.Tipo.retangulo,")],
    },
    "area_aprox -> calcular_area": {
        FORMA: [("pub function area_aprox(Forma f)", "pub function calcular_area(Forma f)")],
        MAIN: [("    print(fm.area_aprox(forma));\n", "    print(fm.calcular_area(forma));\n")],
    },
    "acumular -> somar_passos": {
        CONTA: [("pub function acumular(i32 inicio", "pub function somar_passos(i32 inicio")],
        MAIN: [("    print(ct.acumular(5, passo: 2, vezes: ct.dobro(2)));\n", "    print(ct.somar_passos(5, passo: 2, vezes: ct.dobro(2)));\n"),
               ("    expect(ct.acumular(1) == 4);\n", "    expect(ct.somar_passos(1) == 4);\n")],
    },
    "Placar.rodadas -> partidas": {
        MAIN: [("    i32 rodadas = 0;\n", "    i32 partidas = 0;\n"),
               ("    return Placar{pontos: novos, rodadas: p.rodadas + 1};\n", "    return Placar{pontos: novos, partidas: p.partidas + 1};\n"),
               ('    print(f"placar {placar.pontos} em {placar.rodadas}");\n', '    print(f"placar {placar.pontos} em {placar.partidas}");\n')],
    },
    "main.soma -> resultante": {
        MAIN: [("    const soma = vet.somar_vetor(a, b: b);\n", "    const resultante = vet.somar_vetor(a, b: b);\n"),
               ("centro: soma, peso: 2}", "centro: resultante, peso: 2}"),
               ("{vet.comprimento_quadrado(soma)}", "{vet.comprimento_quadrado(resultante)}")],
    },
}

PROJ_TROCAR = {
    "trocar_no main:atualizar/corpo[0]/valor": {MAIN: [("    const novos = p.pontos + ganho;\n", "    const novos = ganho + p.pontos;\n")]},
    "trocar_no geo/forma:area_aprox/corpo[4]/valor": {FORMA: [("    return base * f.peso + extra;\n", "    return extra + f.peso * base;\n")]},
    "trocar_no util/conta:dobro/corpo[0]/valor": {CONTA: [("    return n * 2;\n", "    return n + n;\n")]},
    "trocar_no main:main/corpo[12]/valor": {MAIN: [("    const escalado = ct.dobro(vet.ESCALA);\n", "    const escalado = vet.ESCALA * 2;\n")]},
    "trocar_no geo/forma:area_aprox/corpo[1]": {FORMA: [("        base = 4;\n", "        base = 2 + 2;\n")]},
    "trocar_corpo util/conta:dobro": {CONTA: [("    return n * 2;\n", "    return n + n;\n")]},
    "trocar_corpo geo/vetor:comprimento_quadrado": {VETOR: [("    return v.ex * v.ex + v.ey * v.ey;\n", "    const xx = v.ex * v.ex;\n    const yy = v.ey * v.ey;\n    return xx + yy;\n")]},
    "trocar_corpo main:nota_da_faixa": {MAIN: [("    if (f == Faixa.alta) {\n        return 3;\n    }\n    if (f == Faixa.media) {\n        return 2;\n    }\n    return 1;\n",
                                                 "    i32 nota = 1;\n    if (f == Faixa.media) {\n        nota = 2;\n    }\n    if (f == Faixa.alta) {\n        nota = 3;\n    }\n    return nota;\n")]},
    "trocar_corpo main:test:acumular": {MAIN: [("    expect(ct.acumular(1) == 4);\n", "    expect(ct.acumular(1, passo: 1, vezes: 3) == 4);\n")]},
    "trocar_corpo geo/forma:area_aprox": {FORMA: [("    const extra = f.centro.ex as i32;\n    return base * f.peso + extra;\n", "    return base * f.peso + f.centro.ex as i32;\n")]},
}

# ---------------------------------------------------------------- proj2

ARIT = "calc/aritmetica.fj"
FORMAS = "calc/formas.fj"
TEXTO = "util/texto.fj"
MAIN2 = "main.fj"

CABECALHO_TEXTO = "procs de texto sem dependencia de outro modulo.\n\n// Cerca"
FIM_DO_TEXTO = "    i32 simbolo = 45;\n}\n"
FIM_DA_ARIT = "    return somar(p.esq, b: p.dir);\n}\n"
FIM_DO_MAIN = "    expect(fo.area(fo.Retangulo{largura: 2, altura: 5}) == 10);\n}\n"

INSERIR = {
    "depois_de somar (aritmetica)": {ARIT: [(
        "    return a + b;\n}\n\n// Dobra o valor",
        "    return a + b;\n}\n\n// Subtrai dois inteiros.\npub function subtrair(i32 a, i32 b): i32 {\n    return a - b;\n}\n\n// Dobra o valor")]},
    "antes_de dobrar, com comentario colado (aritmetica)": {ARIT: [(
        "}\n\n// Dobra o valor sem passar do limite.\n",
        "}\n\npub function metade(i32 n): i32 {\n    return n / 2;\n}\n\n// Dobra o valor sem passar do limite.\n")]},
    "no_fim (aritmetica)": {ARIT: [(FIM_DA_ARIT, FIM_DA_ARIT + "\npub const i32 TETO = 1000;\n")]},
    "no_inicio_depois_dos_imports (formas)": {FORMAS: [(
        'import "calc/aritmetica" as ar;\n\npub enum Cor',
        'import "calc/aritmetica" as ar;\n\npub const i32 LADOS = 4;\n\npub enum Cor')]},
    "no_inicio_depois_dos_imports sem import (texto)": {TEXTO: [(CABECALHO_TEXTO, "procs de texto sem dependencia de outro modulo.\n\npub const i32 SEPARADOR = 45;\n\n// Cerca")]},
    "no_fim no arquivo raiz (main)": {MAIN2: [(FIM_DO_MAIN, FIM_DO_MAIN + "\nfunction extra(): i32 {\n    return 7;\n}\n")]},
    "depois_de Retangulo (struct, formas)": {FORMAS: [(
        "    Cor cor = Cor.vermelho;\n}\n\n// Ponto no plano",
        "    Cor cor = Cor.vermelho;\n}\n\npub struct Ponto3 {\n    i32 x = 0;\n    i32 y = 0;\n    i32 z = 0;\n}\n\n// Ponto no plano")]},
    "antes_de Par, sem comentario (aritmetica)": {ARIT: [(
        "pub enum Modo { rapido, lento }\n\npub struct Par {",
        "pub enum Modo { rapido, lento }\n\npub enum Sinal { menos, mais }\n\npub struct Par {")]},
    "no_fim pelo arquivo util/texto.fj": {TEXTO: [(FIM_DO_TEXTO, FIM_DO_TEXTO + "\npub function eco(i32 n): i32 {\n    return n;\n}\n")]},
    "duas insercoes em pontos diferentes (texto)": {TEXTO: [
        ("    return s;\n}\n\n// Quantas casas", "    return s;\n}\n\npub const i32 A1 = 1;\n\n// Quantas casas"),
        ("    return total as i32;\n}\n\npub struct Marca", "    return total as i32;\n}\n\npub const i32 A2 = 2;\n\npub struct Marca")]},
}

REMOVER = {
    "obsoleta (pub, comentario colado, meio do arquivo)": {ARIT: [("// Ninguem usa esta.\npub function obsoleta(i32 n): i32 {\n    return n - 1;\n}\n\n", "")]},
    "moldura (primeira declaracao depois do cabecalho)": {TEXTO: [("// Cerca o texto de colchetes.\npub function moldura(str s): str {\n    if (s == \"\") {\n        return \"vazio\";\n    }\n    return s;\n}\n\n", "")]},
    "sobra (ultima declaracao do arquivo)": {FORMAS: [("    return 1;\n}\n\n// Sem uso.\nfunction sobra(Retangulo r): i32 {\n    return r.altura;\n}\n", "    return 1;\n}\n")]},
    "MINIMO (const)": {ARIT: [("// Piso do limite; sem uso.\npub const i32 MINIMO = 0;\n\n", "")]},
    "Modo (enum)": {ARIT: [("// Modo de calculo; sem uso.\npub enum Modo { rapido, lento }\n\n", "")]},
    "Ponto (struct)": {FORMAS: [("// Ponto no plano; sem uso.\npub struct Ponto {\n    i32 x = 0;\n    i32 y = 0;\n}\n\n", "")]},
    "dobro_area (o import ar continua em uso)": {FORMAS: [("// Dobro da area; sem uso.\npub function dobro_area(Retangulo r): i32 {\n    return ar.somar(area(r), b: area(r));\n}\n\n", "")]},
    "legenda (o import tx fica sem uso e sai)": {MAIN2: [('import "util/texto" as tx;\n', ""),
                                                       ("// Casas de um numero; sem uso.\nfunction legenda(i32 n): i32 {\n    return tx.casas(n);\n}\n\n", "")]},
    "Marca (ultima, sem comentario)": {TEXTO: [("    return total as i32;\n}\n\npub struct Marca {\n    i32 simbolo = 45;\n}\n", "    return total as i32;\n}\n")]},
    "PASSOS (const logo depois dos imports)": {MAIN2: [("const i32 PASSOS = 3;\n\n", "")]},
}

COM_DOBRAR = "// Dobra o valor sem passar do limite.\npub function dobrar(i32 n): i32 {\n    return limitar(n * 2);\n}\n\n"
IMPORT_ARIT_NO_TEXTO = (CABECALHO_TEXTO, 'procs de texto sem dependencia de outro modulo.\n\nimport "calc/aritmetica";\n\n// Cerca')
CAB_ARIT = "usam por apelido.\n\npub const i32 LIMITE"

MOVER = {
    "dobrar: calc/aritmetica -> util/texto": {
        ARIT: [(COM_DOBRAR, ""), ("\nfunction limitar(i32 n): i32 {", "\npub function limitar(i32 n): i32 {")],
        FORMAS: [('import "calc/aritmetica" as ar;\n\npub enum', 'import "calc/aritmetica" as ar;\nimport "util/texto";\n\npub enum'),
                 ("    return ar.dobrar(r.largura + r.altura);\n", "    return texto.dobrar(r.largura + r.altura);\n")],
        MAIN2: [("    print(ar.dobrar(60));\n", "    print(tx.dobrar(60));\n")],
        TEXTO: [IMPORT_ARIT_NO_TEXTO,
                (FIM_DO_TEXTO, FIM_DO_TEXTO + "\n// Dobra o valor sem passar do limite.\npub function dobrar(i32 n): i32 {\n    return aritmetica.limitar(n * 2);\n}\n")],
    },
    "triplicar: calc/aritmetica -> main (raiz)": {
        ARIT: [("// Triplica o valor; so o main usa.\npub function triplicar(i32 n): i32 {\n    return n * 3;\n}\n\n", "")],
        MAIN2: [("    print(ar.triplicar(7));\n", "    print(triplicar(7));\n"),
                (FIM_DO_MAIN, FIM_DO_MAIN + "\n// Triplica o valor; so o main usa.\npub function triplicar(i32 n): i32 {\n    return n * 3;\n}\n")],
    },
    "somar_par: calc/aritmetica -> util/texto": {
        ARIT: [("}\n\npub function somar_par(Par p): i32 {\n    return somar(p.esq, b: p.dir);\n}\n", "}\n")],
        MAIN2: [("    return ar.somar_par(par);\n", "    return tx.somar_par(par);\n")],
        TEXTO: [IMPORT_ARIT_NO_TEXTO,
                (FIM_DO_TEXTO, FIM_DO_TEXTO + "\npub function somar_par(aritmetica.Par p): i32 {\n    return aritmetica.somar(p.esq, b: p.dir);\n}\n")],
    },
    "Par: calc/aritmetica -> util/texto": {
        ARIT: [("pub struct Par {\n    i32 esq = 0;\n    i32 dir = 0;\n}\n\n", ""), (CAB_ARIT, 'usam por apelido.\n\nimport "util/texto";\n\npub const i32 LIMITE'),
               ("pub function somar_par(Par p): i32 {", "pub function somar_par(texto.Par p): i32 {")],
        MAIN2: [("function rotulo(ar.Par par): i32 {", "function rotulo(tx.Par par): i32 {"), ("    print(rotulo(ar.Par{esq: 2, dir: 5}));\n", "    print(rotulo(tx.Par{esq: 2, dir: 5}));\n")],
        TEXTO: [(FIM_DO_TEXTO, FIM_DO_TEXTO + "\npub struct Par {\n    i32 esq = 0;\n    i32 dir = 0;\n}\n")],
    },
    "Cor: calc/formas -> calc/aritmetica": {
        FORMAS: [("pub enum Cor { vermelho, verde, azul }\n\n", ""), ("    Cor cor = Cor.vermelho;\n", "    ar.Cor cor = ar.Cor.vermelho;\n"),
                 ("pub function codigo_da_cor(Cor c): i32 {", "pub function codigo_da_cor(ar.Cor c): i32 {"),
                 ("    if (c == Cor.verde) {\n", "    if (c == ar.Cor.verde) {\n"), ("    if (c == Cor.azul) {\n", "    if (c == ar.Cor.azul) {\n")],
        MAIN2: [("cor: fo.Cor.verde}", "cor: ar.Cor.verde}"), ("    print(fo.codigo_da_cor(fo.Cor.azul));\n", "    print(fo.codigo_da_cor(ar.Cor.azul));\n")],
        ARIT: [(FIM_DA_ARIT, FIM_DA_ARIT + "\npub enum Cor { vermelho, verde, azul }\n")],
    },
    "LIMITE: calc/aritmetica -> util/texto": {
        ARIT: [("pub const i32 LIMITE = 100;\n\n", ""), (CAB_ARIT.replace("\n\npub const i32 LIMITE", "\n\n// Piso do limite"), 'usam por apelido.\n\nimport "util/texto";\n\n// Piso do limite'),
               ("    if (n > LIMITE) {\n        return LIMITE;\n", "    if (n > texto.LIMITE) {\n        return texto.LIMITE;\n")],
        MAIN2: [("    print(ar.LIMITE);\n", "    print(tx.LIMITE);\n")],
        TEXTO: [(FIM_DO_TEXTO, FIM_DO_TEXTO + "\npub const i32 LIMITE = 100;\n")],
    },
    "legenda: main -> util/texto (o import tx sai do main)": {
        MAIN2: [('import "util/texto" as tx;\n', ""), ("// Casas de um numero; sem uso.\nfunction legenda(i32 n): i32 {\n    return tx.casas(n);\n}\n\n", "")],
        TEXTO: [(FIM_DO_TEXTO, FIM_DO_TEXTO + "\n// Casas de um numero; sem uso.\nfunction legenda(i32 n): i32 {\n    return casas(n);\n}\n")],
    },
    "resumo: main -> calc/formas": {
        MAIN2: [("// Resumo de um retangulo: area mais um.\nfunction resumo(fo.Retangulo r): i32 {\n    return fo.area(r) + ar.somar(0, b: 1);\n}\n\n", ""),
                ("    return resumo(a) + resumo(b);\n", "    return fo.resumo(a) + fo.resumo(b);\n"),
                ('    print(f"resumo {resumo(r)} perimetro {fo.perimetro(r)}");\n', '    print(f"resumo {fo.resumo(r)} perimetro {fo.perimetro(r)}");\n')],
        FORMAS: [("    return r.altura;\n}\n", "    return r.altura;\n}\n\n// Resumo de um retangulo: area mais um.\npub function resumo(Retangulo r): i32 {\n    return area(r) + ar.somar(0, b: 1);\n}\n")],
    },
    "rotulo: main -> calc/aritmetica": {
        MAIN2: [("function rotulo(ar.Par par): i32 {\n    return ar.somar_par(par);\n}\n\n", ""),
                ("    print(rotulo(ar.Par{esq: 2, dir: 5}));\n", "    print(ar.rotulo(ar.Par{esq: 2, dir: 5}));\n")],
        ARIT: [(FIM_DA_ARIT, FIM_DA_ARIT + "\npub function rotulo(Par par): i32 {\n    return somar_par(par);\n}\n")],
    },
    "codigo_da_cor: calc/formas -> util/texto (texto passa a importar formas)": {
        FORMAS: [("// Valor numerico da cor.\npub function codigo_da_cor(Cor c): i32 {\n    if (c == Cor.verde) {\n        return 2;\n    }\n    if (c == Cor.azul) {\n        return 3;\n    }\n    return 1;\n}\n\n", "")],
        MAIN2: [("    print(fo.codigo_da_cor(fo.Cor.azul));\n", "    print(tx.codigo_da_cor(fo.Cor.azul));\n")],
        TEXTO: [(CABECALHO_TEXTO, 'procs de texto sem dependencia de outro modulo.\n\nimport "calc/formas";\n\n// Cerca'),
                (FIM_DO_TEXTO, FIM_DO_TEXTO + "\n// Valor numerico da cor.\npub function codigo_da_cor(formas.Cor c): i32 {\n    if (c == formas.Cor.verde) {\n        return 2;\n    }\n    if (c == formas.Cor.azul) {\n        return 3;\n    }\n    return 1;\n}\n")],
    },
}
