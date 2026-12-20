# -*- coding: utf-8 -*-
"""Constroi os casos dourados do benchmark do ADR-01 (Forja).

Versao: 1.0.0 | 2026-11-07
Entrada: nenhuma. Saida: <caso>.fj + <caso>.esperado.txt (ok) ou <caso>.esperado.jsonl (erro)
e manifesto.json (SHA-256 de cada arquivo), todos nesta pasta.

Nos casos de erro, o marcador `@@` fica ANTES do caractere onde o contrato manda
reportar; o construtor tira o marcador e calcula linha e coluna (1-based, bytes).
Arquivos em LF, UTF-8 sem BOM. Reversao: apagar os arquivos gerados e rodar de novo.
"""
import hashlib
import json
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
MARCADOR = "@@"

LISTA_OK = []    # (Nome, Fonte, Saida esperada)
LISTA_ERRO = []  # (Nome, Codigo, Fonte com marcador)


def CasoOk(Nome, Fonte, Saida):
    LISTA_OK.append((Nome, Fonte, Saida))


def CasoErro(Nome, Codigo, Fonte):
    LISTA_ERRO.append((Nome, Codigo, Fonte))


# ---------------------------------------------------------------- casos que compilam e rodam
CasoOk("ok_01_ola", """/* forja v2 */ function main() {
    print(42);
}
""", ["42"])

CasoOk("ok_02_aritmetica", """/* forja v2 */ function main() {
    print(2 + 3 * 4);
    print((2 + 3) * 4);
    print(17 / 5);
    print(17 % 5);
    print(-17 / 5);
    print(-17 % 5);
    const a = 10;
    const b = 3;
    print(a - b - 1);
    print(a > b);
    print(a == b);
    print(a != b);
    print(a <= 10);
}
""", ["14", "20", "3", "2", "-3", "-2", "6", "true", "false", "true", "true"])

CasoOk("ok_03_lacos", """/* forja v2 */ function main() {
    var soma = 0;
    for (var i = 1; i < 11; i++) {
        soma += i;
    }
    print(soma);
    var n = 0;
    while (n < 5) {
        n += 1;
    }
    print(n);
    if (soma > 50) {
        print(1);
    } else if (soma > 20) {
        print(2);
    } else {
        print(3);
    }
}
""", ["55", "5", "1"])

CasoOk("ok_04_const", """/* forja v2 */ const int LIMITE = 100;
const int PASSO = 7;

function main() {
    var x = 0;
    while (x < LIMITE) {
        x += PASSO;
    }
    print(x);
}
""", ["105"])

CasoOk("ok_05_struct_padrao", """/* forja v2 */ struct Heroi {
    i32 vida in 0..=100 = 100;
    int ouro;
    bool forte = true;
    int nivel = 1;
}

function main() {
    const h = Heroi{};
    print(h.vida);
    print(h.ouro);
    print(h.forte);
    print(h.nivel);
    var k = Heroi{ouro: 7, forte: false};
    k.nivel += 2;
    print(k.ouro);
    print(k.forte);
    print(k.nivel);
}
""", ["100", "0", "true", "1", "7", "false", "3"])

CasoOk("ok_06_struct_ponteiro", """/* forja v2 */ struct Grifo {
    i32 vida in 0..=100 = 100;
    int velocidade = 8;
    int x = 0;
}

function mover(*Grifo g, int passos) {
    g.x += g.velocidade * passos;
    g.vida -= 10;
}

function main() {
    var g = Grifo{velocidade: 3};
    mover(&g, passos: 4);
    mover(&g, passos: 1);
    print(g.x);
    print(g.vida);
}
""", ["15", "80"])

CasoOk("ok_07_unidades", """/* forja v2 */ unit f32 Metros;
unit f32 Segundos;
unit MetrosPorSegundo = Metros/Segundos;

function distancia(MetrosPorSegundo v, Segundos dt): Metros {
    return v * dt;
}

function main() {
    const MetrosPorSegundo v = 8.0;
    const Segundos t = 0.5;
    const Metros d = distancia(v, dt: t);
    print(d as int);
    const MetrosPorSegundo r = d / t;
    print(r as int);
}
""", ["4", "8"])

CasoOk("ok_08_argumento_nomeado", """/* forja v2 */ function area(int largura, int altura = 2, int escala = 1): int {
    return largura * altura * escala;
}

function main() {
    print(area(3));
    print(area(3, altura: 5));
    print(area(3, escala: 4));
    print(area(3, altura: 5, escala: 2));
}
""", ["6", "15", "24", "30"])

CasoOk("ok_09_recursao", """/* forja v2 */ function fatorial(int n): int {
    if (n <= 1) {
        return 1;
    }
    return n * fatorial(n - 1);
}

function fib(int n): int {
    var a = 0;
    var b = 1;
    for (var i = 0; i < n; i++) {
        const t = a + b;
        a = b;
        b = t;
    }
    return a;
}

function main() {
    print(fatorial(10));
    print(fib(20));
}
""", ["3628800", "6765"])

CasoOk("ok_10_faixa_valida", """/* forja v2 */ struct Alvo {
    i32 vida in 0..=100 = 100;
    int nivel in 1..<10 = 1;
}

function main() {
    const a = Alvo{vida: 55, nivel: 9};
    print(a.vida);
    print(a.nivel);
    const b = Alvo{};
    print(b.vida);
    print(b.nivel);
}
""", ["55", "9", "100", "1"])

CasoOk("ok_11_conversao", """/* forja v2 */ function main() {
    const int a = 7;
    const f = a as f32;
    const g = f / 2.0;
    print(g as int);
    const h = 0.0 - g;
    print(h as int);
    const i32 c = a as i32;
    print(c);
    const big = c as int;
    print(big + 1);
}
""", ["3", "-3", "7", "8"])

CasoOk("ok_12_struct_com_unidade", """/* forja v2 */ unit f32 Metros;
unit f32 Segundos;
unit MetrosPorSegundo = Metros/Segundos;

struct Corpo {
    MetrosPorSegundo velocidade = 8.0;
    Metros posicao = 0.0;
}

function mover(*Corpo c, Segundos dt) {
    c.posicao += c.velocidade * dt;
}

function main() {
    var c = Corpo{velocidade: 10.0};
    mover(&c, dt: 0.5);
    mover(&c, dt: 0.25);
    print(c.posicao as int);
    var d = Corpo{};
    mover(&d, dt: 1.0);
    print(d.posicao as int);
}
""", ["7", "8"])

CasoOk("ok_13_logica", """/* forja v2 */ function main() {
    const a = true;
    const b = false;
    print(a && b);
    print(a || b);
    print(!b);
    print(a && !b);
    const n = 5;
    if (n > 3 && n < 10) {
        print(1);
    }
    if (n < 3 || n == 5) {
        print(2);
    }
}
""", ["false", "true", "true", "true", "1", "2"])

CasoOk("ok_14_literal_de_struct", """/* forja v2 */ struct Ponto {
    int x;
    int y = 2;
}

struct Caixa {
    int largura = 4;
    int altura = 5;
    int origem = 0;
}

function area(*Caixa c): int {
    return c.largura * c.altura;
}

function main() {
    const p = Ponto{x: 3};
    print(p.x + p.y);
    var c = Caixa{altura: 10};
    print(area(&c));
    c.largura = 6;
    print(area(&c));
}
""", ["5", "40", "60"])

CasoOk("ok_15_dimensao_derivada", """/* forja v2 */ unit f32 Metros;
unit f32 Segundos;
unit Area = Metros*Metros;
unit Velocidade = Metros/Segundos;
unit Aceleracao = Velocidade/Segundos;

function main() {
    const Metros lado = 3.0;
    const Area a = lado * lado;
    print(a as int);
    const Velocidade v = 6.0;
    const Segundos t = 2.0;
    const Aceleracao acel = v / t;
    print(acel as int);
    const Metros distancia = v * t;
    print(distancia as int);
    const razao = distancia / lado;
    print(razao as int);
}
""", ["9", "3", "12", "4"])

CasoOk("ok_16_proc_bool", """/* forja v2 */ function par(int n): bool {
    return n % 2 == 0;
}

function contar(int limite): int {
    var c = 0;
    for (var i = 0; i < limite; i++) {
        if (par(i)) {
            c += 1;
        }
    }
    return c;
}

function main() {
    print(par(4));
    print(par(7));
    print(contar(10));
}
""", ["true", "false", "5"])

CasoOk("ok_17_declaracao_fora_de_ordem", """/* forja v2 */ function somar(*Par p): int {
    return p.a + p.b;
}

struct Par {
    int a = 1;
    int b = 2;
}

function main() {
    var p = Par{b: 5};
    print(somar(&p));
}
""", ["6"])

# ---------------------------------------------------------------- casos de erro (1 erro cada)
CasoErro("err_E0001_caractere", "E0001", """/* forja v2 */ function main() {
    int x = 5 @@@;
    print(x);
}
""")

CasoErro("err_E0001_string_aberta", "E0001", """/* forja v2 */ function main() {
    str s = @@"abc
    print(1);
}
""")

CasoErro("err_E0101_nome_esperado", "E0101", """/* forja v2 */ function main() {
    var @@= 5;
    print(1);
}
""")

CasoErro("err_E0101_expressao", "E0101", """/* forja v2 */ function main() {
    print(1 + @@);
}
""")

CasoErro("err_E0101_fim_de_arquivo", "E0101", """/* forja v2 */ function main() {
    print(1);
}
function outro() {
    print(2);
@@""")

CasoErro("err_E0101_dois_comandos_na_linha", "E0101", """/* forja v2 */ function main() {
    int a = 1 @@int b = 2;
    print(a);
}
""")

CasoErro("err_E0201_variavel", "E0201", """/* forja v2 */ function main() {
    print(@@y);
}
""")

CasoErro("err_E0201_campo", "E0201", """/* forja v2 */ struct Grifo {
    int vida = 1;
}

function main() {
    const g = Grifo{};
    print(g.@@mana);
}
""")

CasoErro("err_E0201_proc", "E0201", """/* forja v2 */ function main() {
    @@foo(1);
}
""")

CasoErro("err_E0201_tipo_de_parametro", "E0201", """/* forja v2 */ function f(@@Foo a) {
    print(1);
}

function main() {
    print(2);
}
""")

CasoErro("err_E0201_sem_main", "E0201", """@@/* forja v2 */ function outro() {
    print(1);
}
""")

CasoErro("err_E0301_real_em_i32", "E0301", """/* forja v2 */ function main() {
    const i32 x = @@1.5;
    print(x);
}
""")

CasoErro("err_E0301_i32_com_int", "E0301", """/* forja v2 */ function main() {
    const i32 a = 1;
    const int b = @@a;
    print(b);
}
""")

CasoErro("err_E0301_operador_bool", "E0301", """/* forja v2 */ function main() {
    print(1 @@+ true);
}
""")

CasoErro("err_E0301_print_array", "E0301", """/* forja v2 */ function main() {
    const [3]i32 v = {};
    print(@@v);
}
""")

CasoErro("err_E0301_condicao", "E0301", """/* forja v2 */ function main() {
    if (@@1) {
        print(1);
    }
}
""")

CasoErro("err_E0301_retorno", "E0301", """/* forja v2 */ function f(): int {
    return @@true;
}

function main() {
    print(f());
}
""")

CasoErro("err_E0302_sem_return", "E0302", """/* forja v2 */ function f(): int {
    const x = 1;
@@}

function main() {
    print(f());
}
""")

CasoErro("err_E0412_soma", "E0412", """/* forja v2 */ unit f32 Metros;
unit f32 Segundos;

function main() {
    const Metros d = 1.0;
    const Segundos t = 2.0;
    const s = d @@+ t;
    print(1);
}
""")

CasoErro("err_E0412_inicializador", "E0412", """/* forja v2 */ unit f32 Metros;
unit f32 Segundos;

function main() {
    const Metros d = 1.0;
    const Segundos t = @@d;
    print(1);
}
""")

CasoErro("err_E0412_produto_sem_unidade", "E0412", """/* forja v2 */ unit f32 Metros;

function main() {
    const Metros lado = 3.0;
    const a = lado @@* lado;
    print(1);
}
""")

CasoErro("err_E0412_f32_com_unidade", "E0412", """/* forja v2 */ unit f32 Metros;

function main() {
    const Metros x = 1.0;
    const f32 z = 2.0;
    const y = x @@+ z;
    print(1);
}
""")

CasoErro("err_E0412_argumento", "E0412", """/* forja v2 */ unit f32 Metros;
unit f32 Segundos;

function andar(Metros d) {
    print(1);
}

function main() {
    const Segundos t = 1.0;
    andar(@@t);
}
""")

CasoErro("err_E0420_padrao_do_campo", "E0420", """/* forja v2 */ struct Grifo {
    i32 vida in 0..=100 = @@150;
}

function main() {
    print(1);
}
""")

CasoErro("err_E0420_literal_negativo", "E0420", """/* forja v2 */ struct Grifo {
    i32 vida in 0..=100 = 100;
}

function main() {
    var g = Grifo{vida: @@-1};
    print(g.vida);
}
""")

CasoErro("err_E0420_limite_exclusivo", "E0420", """/* forja v2 */ struct Nivel {
    int n in 0..<10 = @@10;
}

function main() {
    print(1);
}
""")

CasoErro("err_E0420_literal_acima", "E0420", """/* forja v2 */ struct Grifo {
    i32 vida in 0..=100 = 100;
}

function main() {
    var g = Grifo{vida: @@101};
    print(g.vida);
}
""")

CasoErro("err_E0501_fora_de_ordem", "E0501", """/* forja v2 */ function area(int w, int h = 2, int e = 1): int {
    return w * h * e;
}

function main() {
    print(area(3, e: 1, @@h: 2));
}
""")

CasoErro("err_E0501_repetido", "E0501", """/* forja v2 */ function area(int w, int h = 2, int e = 1): int {
    return w * h * e;
}

function main() {
    print(area(3, h: 1, @@h: 2));
}
""")

CasoErro("err_E0502_primeiro_nomeado", "E0502", """/* forja v2 */ function area(int w, int h = 2): int {
    return w * h;
}

function main() {
    print(area(w: 3, @@2));
}
""")  # IA1-L3b (V-06 = B): o 1o nomeado e valido; o erro agora e o posicional DEPOIS do nomeado

CasoErro("err_E0502_posicional_extra", "E0502", """/* forja v2 */ function area(int w, int h = 2): int {
    return w * h;
}

function main() {
    print(area(3, 2, @@1));
}
""")  # IA1-L3b (V-06 = B): o 2o posicional e valido; o erro agora e o argumento que sobra (3 para 2 parametros)

CasoErro("err_E0503_faltando", "E0503", """/* forja v2 */ function dois(int w, int h): int {
    return w * h;
}

function main() {
    print(@@dois(3));
}
""")

CasoErro("err_E0504_argumento_inexistente", "E0504", """/* forja v2 */ function area(int w, int h = 2): int {
    return w * h;
}

function main() {
    print(area(3, @@z: 1));
}
""")

CasoErro("err_E0504_campo_inexistente", "E0504", """/* forja v2 */ struct Grifo {
    int vida = 1;
}

function main() {
    var g = Grifo{@@mana: 1};
    print(g.vida);
}
""")


# ---------------------------------------------------------------- gravacao
def Gravar(Caminho, Texto):
    with open(Caminho, "wb") as Arquivo:
        Arquivo.write(Texto.encode("utf-8"))


def PosicaoDoMarcador(Fonte, Nome):
    if Fonte.count(MARCADOR) != 1:
        raise SystemExit(f"{Nome}: precisa de exatamente 1 marcador {MARCADOR}")
    Indice = Fonte.index(MARCADOR)
    Antes = Fonte[:Indice]
    Linha = Antes.count("\n") + 1
    UltimoLf = Antes.rfind("\n")
    Coluna = len(Antes[UltimoLf + 1:].encode("utf-8")) + 1
    return Fonte.replace(MARCADOR, "", 1), Linha, Coluna


def Construir():
    Manifesto = {"versao": "1.0.0", "casos": []}
    for Nome, Fonte, Saida in LISTA_OK:
        Gravar(os.path.join(PASTA, Nome + ".fj"), Fonte)
        Gravar(os.path.join(PASTA, Nome + ".esperado.txt"), "".join(Linha + "\n" for Linha in Saida))
        Manifesto["casos"].append({"nome": Nome, "tipo": "ok"})
    for Nome, Codigo, Fonte in LISTA_ERRO:
        Limpo, Linha, Coluna = PosicaoDoMarcador(Fonte, Nome)
        Gravar(os.path.join(PASTA, Nome + ".fj"), Limpo)
        Esperado = {"codigo": Codigo, "arquivo": Nome + ".fj", "linha": Linha, "coluna": Coluna}
        Gravar(os.path.join(PASTA, Nome + ".esperado.jsonl"),
               json.dumps(Esperado, ensure_ascii=False) + "\n")
        Manifesto["casos"].append({"nome": Nome, "tipo": "erro", "codigo": Codigo,
                                   "linha": Linha, "coluna": Coluna})
    for Caso in Manifesto["casos"]:
        for Sufixo in (".fj", ".esperado.txt", ".esperado.jsonl"):
            Caminho = os.path.join(PASTA, Caso["nome"] + Sufixo)
            if os.path.exists(Caminho):
                with open(Caminho, "rb") as Arquivo:
                    Chave = "sha256" + Sufixo.replace(".", "_")
                    Caso[Chave] = hashlib.sha256(Arquivo.read()).hexdigest()
    Gravar(os.path.join(PASTA, "manifesto.json"),
           json.dumps(Manifesto, indent=2, ensure_ascii=False) + "\n")
    print(f"ok={len(LISTA_OK)} erro={len(LISTA_ERRO)} total={len(LISTA_OK) + len(LISTA_ERRO)}")


if __name__ == "__main__":
    sys.exit(Construir())
