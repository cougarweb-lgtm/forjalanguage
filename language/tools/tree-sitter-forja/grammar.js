/**
 * grammar.js - gramatica tree-sitter da linguagem Forja (.fj), escrita a mao (nao ha treino).
 * Objetivo: (1) CodeGraph caseiro (cg_search/cg_definition/cg_callers em .fj); (2) cores em editor/GitHub.
 * Versao: 1.0.0   Cobre a sintaxe v2.0 (C + PHP), padrao do compilador desde a 0.54.0.
 *   Fonte da verdade: language\gaveta\gramatica_sintaxe_c_php.txt (e doc\cartao.txt).
 * Changelog: 1.0.0 - SINTAXE v2.0: ';' terminador (o scanner externo _nl saiu; src/scanner.c virou um stub vazio so porque o
 *                    indexador do CodeGraph ainda o passa ao gcc); 'function' no lugar de 'proc'; 'T x = v;' / 'var x = v;' /
 *                    'const x = v;'; ponteiro '*T' e '*p' (sem '^' posfixo); 'foreach (a as x)', 'foreach (a as k => &v)';
 *                    'for (int i = 0; i < n; i++)'; 'switch (x) {...}' e 'switch (var r = f())'; 'if/while (cond)'; argumento nomeado
 *                    'nome: valor' e literal 'Tipo{campo: valor}'; '&& || !' e '^' (xor); '++' '--' '^='; 'break N;'; comentario de bloco;
 *                    inteiro '0o' e '1_000'; real '1e9'; caractere 'a'; campos/enum/union com ',' e ';'; tipo de funcao
 *                    'function(*int a): bool'; 'unit f32 Nome;'; foreign com 'function ...;'. Nos renomeados: proc_declaration ->
 *                    function_declaration, foreign_proc -> foreign_function, proc_type -> function_type, let_statement/for_binding ->
 *                    variable_declaration/let_statement/foreach_statement; dereference_expression -> unario '*' (unary_expression).
 *                    A familia '_expr_cab' (sem literal no cabecalho) caiu: os parenteses da v2 delimitam o cabecalho.
 *            0.9.0 e antes: sintaxe v1 (quebra de linha como terminador, 'proc', 'let', 'x: T', '^T'); ver volta em
 *                    language\gaveta\volta_f7\tree_sitter_antes.zip.
 * Verificacao: python verificar.py   (gera o parser, compila a DLL e confere ZERO erros nos .fj validos do projeto)
 * Reversao: restaurar language\gaveta\volta_f7\tree_sitter_antes.zip sobre esta pasta (e os 2 nomes de no no indexador.py do CodeGraph).
 *
 * COMO ESTENDER: acrescentar a palavra em _item (decl nova), em _statement (comando novo) ou em _type (tipo novo);
 *   expressao nova entra em _expr. Depois: tree-sitter generate, python verificar.py, e (se o no define simbolo) uma linha em
 *   TS_TIPOS_DEFINICAO["forja"] do indexador.py. Nomes de campo usados pelo indexador: name (definicoes) e function (chamadas).
 *
 * DECISAO - declaracao x expressao no inicio do comando: 'T x = v;' comeca por um tipo, '*p = 1;' e 'a.b = 1;' por uma expressao.
 *   Os dois prefixos se parecem ('*int p', 'geo.Ponto p', 'Item x'); o GLR (lista 'conflicts') segue as duas leituras e
 *   descarta a que nao fecha, como a regra do inicio de comando da gramatica oficial.
 * DECISAO - 'foreach (a as x)': o primeiro 'as' fora de parenteses e o separador, entao o iteravel e um operando unario
 *   (sem 'as' e sem operador binario no topo; conta/conversao so entre parenteses).
 */

const PREC = { OR_ELSE: 1, OR: 2, AND: 3, CMP: 4, ADD: 5, MUL: 6, CAST: 7, UNARY: 8, POSTFIX: 9 };

const BINARIOS = [
  [PREC.OR_ELSE, 'or_else'],
  [PREC.OR, '||'],
  [PREC.AND, '&&'],
  [PREC.CMP, ['==', '!=', '<', '<=', '>', '>=']],
  [PREC.ADD, ['+', '-', '|', '^']],
  [PREC.MUL, ['*', '/', '%', '&', '<<', '>>']],
];

function commaSep(rule) {
  return optional(commaSep1(rule));
}

function commaSep1(rule) {
  return seq(rule, repeat(seq(',', rule)));
}

module.exports = grammar({
  name: 'forja',

  word: ($) => $.identifier,

  extras: ($) => [/[ \t\r\f\n]/, $.comment],

  conflicts: ($) => [
    [$.foreach_statement, $._expr],
    [$._type, $.qualified_name],
    [$._name, $.qualified_name],
    [$._name, $._type],
    [$._name, $.soa_type],
    [$._name, $.map_type],
    [$._name, $.bit_set_type],
    [$._name, $.matrix_type],
  ],

  rules: {
    source_file: ($) => seq(repeat($.import_declaration), repeat($._item)),

    import_declaration: ($) => seq(
      'import', field('path', $.string),
      optional(seq('as', field('alias', alias($.identifier, $.alias)))),
      ';',
    ),

    // apelido.nome (modulo importado): onde cabe nome de tipo e de literal de struct
    qualified_name: ($) => seq(field('module', alias($.identifier, $.alias)), '.', field('name', $.identifier)),

    // ---------------------------------------------------------------- declaracoes
    _item: ($) => seq(
      repeat(field('modifier', alias(choice('pub', 'export'), $.modifier))),
      choice(
        $.unit_declaration,
        $.const_declaration,
        $.struct_declaration,
        $.enum_declaration,
        $.union_declaration,
        $.function_declaration,
        $.test_declaration,
        $.foreign_block,
        $.static_assert_declaration,
      ),
    ),

    // static_assert(cond, msg: "...") no topo. Palavra por regex (nao string) para nao reservar o nome.
    static_assert_declaration: ($) => seq(
      field('function', alias(/static_assert/, $.identifier)), field('arguments', $.argument_list), ';',
    ),

    // 'unit f32 Metros;' ou 'unit Vel = Metros / Segundos;'
    unit_declaration: ($) => seq(
      'unit',
      choice(
        seq(field('base', $._type), field('name', $.identifier)),
        seq(field('name', $.identifier), '=', field('left', $.identifier), field('operator', choice('*', '/')), field('right', $.identifier)),
      ),
      ';',
    ),

    const_declaration: ($) => seq(
      'const', field('type', $._type), field('name', $.identifier), '=', field('value', $._expr), ';',
    ),

    struct_declaration: ($) => seq(
      'struct', field('name', alias($.identifier, $.type_identifier)),
      '{', repeat($.field_declaration), '}',
    ),

    field_declaration: ($) => seq(
      field('type', $._type), field('name', $._name),
      optional($.field_range),
      optional(seq('=', field('default', $._expr))),
      ';',
    ),

    field_range: ($) => seq('in', $._limit, choice('..=', '..<'), $._limit),

    _limit: ($) => seq(optional('-'), $.integer),

    enum_declaration: ($) => seq(
      'enum', field('name', alias($.identifier, $.type_identifier)),
      '{', commaSep($.enum_member), optional(','), '}',
    ),

    enum_member: ($) => seq(field('name', $.identifier), optional(seq('=', field('value', $._limit)))),

    union_declaration: ($) => seq(
      'union', field('name', alias($.identifier, $.type_identifier)),
      '{', commaSep($.union_variant), optional(','), '}',
    ),

    union_variant: ($) => field('type', $._type),

    function_declaration: ($) => seq(
      'function', field('name', $.identifier), $.parameter_list,
      optional(seq(':', field('return_type', $._return_type))),
      field('body', $.block),
    ),

    parameter_list: ($) => seq('(', commaSep($.parameter), optional(','), ')'),

    parameter: ($) => seq(
      field('type', $._type), field('name', $._name),
      optional(seq('=', field('default', $._expr))),
    ),

    // palavras de tipo (soa, bit_set, map, matrix) tambem servem de nome de variavel/campo/parametro (ex.: 'soa' em sem_soa.fj)
    _name: ($) => choice($.identifier, alias(choice('soa', 'bit_set', 'map', 'matrix'), $.identifier)),

    // tipo de erro depois de '!': 'Erro' ou 'modulo.Erro'
    _error_type: ($) => choice(alias($.identifier, $.type_identifier), $.qualified_name),

    _return_type: ($) => choice(
      seq($._type, optional(seq('!', field('error', $._error_type)))),
      seq('!', field('error', $._error_type)),
      $.tuple_return,
    ),

    tuple_return: ($) => seq(
      '(', commaSep1($.tuple_element), ')',
      optional(seq('!', field('error', $._error_type))),
    ),

    tuple_element: ($) => seq(field('type', $._type), field('name', $._name)),

    test_declaration: ($) => seq('test', field('name', $.string), field('body', $.block)),

    foreign_block: ($) => seq(
      'foreign', '{', repeat1(choice($.link_declaration, $.opaque_declaration, $.foreign_function)), '}',
    ),

    opaque_declaration: ($) => seq('opaque', field('name', alias($.identifier, $.type_identifier)), ';'),

    link_declaration: ($) => seq('link', field('library', $.string), ';'),

    foreign_function: ($) => seq(
      'function', field('name', $.identifier), optional(seq('=', field('c_name', $.string))), $.parameter_list,
      optional(seq(':', field('return_type', $._return_type))),
      optional($.ownership_clause),
      ';',
    ),

    // clausula de posse sufixo do foreign (no maximo uma); as palavras so valem ali (nao reservadas: o word devolve identifier)
    ownership_clause: ($) => choice(
      seq('creates', optional(field('param', $.identifier))),
      seq('destroys', field('param', $.identifier)),
      seq('takes', field('param', $.identifier)),
      'ends',
    ),

    // ---------------------------------------------------------------- tipos
    _type: ($) => choice(
      alias($.identifier, $.type_identifier),
      $.qualified_name,
      $.pointer_type,
      $.optional_type,
      $.array_type,
      $.slice_type,
      $.dynamic_array_type,
      $.map_type,
      $.bit_set_type,
      $.soa_type,
      $.matrix_type,
      $.function_type,
    ),

    pointer_type: ($) => seq('*', field('element', $._type)),
    optional_type: ($) => seq('?', field('element', $._type)),
    array_type: ($) => seq('[', field('size', choice($.integer, $.identifier)), ']', field('element', $._type)),
    slice_type: ($) => seq('[', ']', field('element', $._type)),
    dynamic_array_type: ($) => seq(
      '[', 'dynamic', optional(seq(',', field('capacity', choice($.integer, $.identifier)))), ']', field('element', $._type)),
    map_type: ($) => seq('map', '[', field('key', $._type), ']', field('value', $._type)),
    bit_set_type: ($) => seq('bit_set', '[', field('element', $._type), ']'),
    soa_type: ($) => seq('soa', '[', field('size', choice($.integer, $.identifier, 'dynamic')), ']', field('element', $._type)),
    matrix_type: ($) => seq('matrix', '[', field('rows', choice($.integer, $.identifier)), ',', field('columns', choice($.integer, $.identifier)), ']', field('element', $._type)),

    function_type: ($) => prec.right(seq(
      'function', '(', commaSep(seq(field('type', $._type), field('name', $.identifier))), ')',
      optional(seq(':', field('return_type', $._type))),
    )),

    // ---------------------------------------------------------------- comandos
    block: ($) => seq('{', repeat($._statement), '}'),

    _statement: ($) => choice(
      $.variable_declaration,
      $.let_statement,
      $.assignment_statement,
      $.increment_statement,
      $.expression_statement,
      $.if_statement,
      $.while_statement,
      $.for_statement,
      $.foreach_statement,
      $.switch_statement,
      $.return_statement,
      $.break_statement,
      $.continue_statement,
      $.defer_statement,
    ),

    // 'T x = v;' e 'const T x = v;'
    variable_declaration: ($) => seq(
      optional('const'), field('type', $._type), field('name', $._name), '=', field('value', $._expr), ';',
    ),

    // 'var x = v;', 'const x = v;', 'var a, b = f();' (o nome '_' descarta)
    let_statement: ($) => seq(
      choice('var', 'const'),
      field('name', $._name), repeat(seq(',', field('name', $._name))),
      '=', field('value', $._expr), ';',
    ),

    assignment_statement: ($) => seq(
      field('target', $._expr),
      field('operator', choice('=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=')),
      field('value', $._expr), ';',
    ),

    increment_statement: ($) => seq(field('target', $._expr), field('operator', choice('++', '--')), ';'),

    expression_statement: ($) => seq($._expr, ';'),

    if_statement: ($) => seq(
      'if', '(', field('condition', $._expr), ')', field('consequence', $.block),
      optional(field('alternative', $.else_clause)),
    ),

    else_clause: ($) => seq('else', choice($.block, $.if_statement)),

    while_statement: ($) => seq('while', '(', field('condition', $._expr), ')', field('body', $.block)),

    // for (int i = 0; i < n; i++) / for (var i = 1; i <= n; i++)
    for_statement: ($) => seq(
      'for', '(',
      choice(field('type', $._type), 'var'), field('name', $.identifier), '=', field('start', $._expr), ';',
      field('condition', $._expr), ';',
      field('step', choice($.increment_clause)),
      ')', field('body', $.block),
    ),

    increment_clause: ($) => seq(field('target', $.identifier), choice('++', '--')),

    // foreach (a as x) / foreach (a as &x) / foreach (a as i => x) / foreach (a as k => &v)
    foreach_statement: ($) => seq(
      'foreach', '(', field('iterable', $._operand), 'as', $.foreach_binding, ')', field('body', $.block),
    ),

    foreach_binding: ($) => choice(
      seq(optional('&'), field('name', $._name)),
      seq(field('name', $._name), '=>', optional('&'), field('name', $._name)),
    ),

    // switch (x) {...} / switch (var r = f()) {...}
    switch_statement: ($) => seq(
      'switch', '(',
      choice(field('value', $._expr), seq('var', field('binding', $.identifier), '=', field('value', $._expr))),
      ')', '{', repeat($.case_clause), '}',
    ),

    case_clause: ($) => seq(
      choice(seq('case', field('target', $._case_target), repeat(seq(',', field('target', $._case_target)))), 'default'), ':',
      repeat($._statement),
    ),

    _case_target: ($) => choice($.none, $.enum_path, $._type),

    // 'case a.b:' e igual na forma para enum_path e tipo qualificado de uniao: prec escolhe enum_path
    enum_path: ($) => prec(1, seq(field('enum', choice($.identifier, $.qualified_name)), '.', field('member', $.identifier))),

    return_statement: ($) => seq('return', optional(commaSep1($._expr)), ';'),

    break_statement: ($) => seq('break', optional($.integer), ';'),

    continue_statement: ($) => seq('continue', ';'),

    defer_statement: ($) => seq('defer', choice($.expression_statement, $.assignment_statement, $.increment_statement)),

    // ---------------------------------------------------------------- expressoes
    _expr: ($) => choice(
      $.binary_expression,
      $.cast_expression,
      $._operand,
    ),

    // operando sem conta nem 'as' no topo (iteravel do foreach)
    _operand: ($) => choice(
      $.unary_expression,
      $.field_expression,
      $.index_expression,
      $.slice_expression,
      $.call_expression,
      $._primary,
    ),

    binary_expression: ($) => choice(...BINARIOS.map(([p, op]) =>
      prec.left(p, seq(field('left', $._expr), field('operator', Array.isArray(op) ? choice(...op) : op), field('right', $._expr))))
    ),

    cast_expression: ($) => prec.left(PREC.CAST, seq(field('value', $._expr), 'as', field('type', $._type))),

    unary_expression: ($) => prec(PREC.UNARY, seq(field('operator', choice('-', '!', '&', '~', '*', 'try')), field('operand', $._expr))),

    field_expression: ($) => prec(PREC.POSTFIX, seq(field('object', $._expr), '.', field('field', $._name))),

    index_expression: ($) => prec(PREC.POSTFIX, seq(
      field('object', $._expr), '[', field('index', $._expr), optional(seq(',', field('index2', $._expr))), ']')),

    slice_expression: ($) => prec(PREC.POSTFIX, seq(
      field('object', $._expr), '[',
      choice('..', seq(field('start', $._expr), choice('..<', '..='), field('end', $._expr))),
      ']')),

    call_expression: ($) => prec(PREC.POSTFIX, seq(field('function', $._expr), field('arguments', $.argument_list))),

    _primary: ($) => choice(
      $.integer, $.real, $.char, $.string, $.fstring, $.boolean, $.none,
      $._name,
      $.parenthesized_expression,
      $.struct_literal,
      $.array_literal,
      $.load_expression,
    ),

    parenthesized_expression: ($) => seq('(', $._expr, ')'),

    load_expression: ($) => seq('#load', '(', $.string, ')'),

    argument_list: ($) => seq('(', commaSep($._argument), optional(','), ')'),

    // tipo composto como argumento (new/make/size_of/transmute): comeca por * ? [ map function...
    _argument: ($) => choice($.named_argument, $._expr, $._type_argument),

    _type_argument: ($) => choice(
      $.pointer_type, $.optional_type, $.array_type, $.slice_type, $.dynamic_array_type,
      $.map_type, $.bit_set_type, $.soa_type, $.matrix_type, $.function_type,
    ),

    named_argument: ($) => seq(field('name', $._name), ':', field('value', choice($._expr, $._type_argument))),

    struct_literal: ($) => seq(
      field('type', choice(alias($.identifier, $.type_identifier), $.qualified_name)),
      '{', commaSep($.field_initializer), optional(','), '}',
    ),

    field_initializer: ($) => seq(field('name', $._name), ':', field('value', $._expr)),

    array_literal: ($) => seq('{', commaSep($._expr), optional(','), '}'),

    // ---------------------------------------------------------------- literais
    integer: () => token(choice(
      /0[xX][0-9A-Fa-f_]+/, /0[bB][01_]+/, /0[oO][0-7_]+/, /[0-9][0-9_]*/,
    )),

    real: () => token(choice(
      /[0-9][0-9_]*\.[0-9][0-9_]*([eE][+-]?[0-9]+)?/,
      /[0-9][0-9_]*[eE][+-]?[0-9]+/,
    )),

    char: () => token(/'([^'\\\n]|\\x[0-9A-Fa-f][0-9A-Fa-f]|\\[^\n])'/),

    string: () => token(/"([^"\\\n]|\\[^\n])*"/),

    fstring: ($) => seq(
      'f"',
      repeat(choice($.fstring_content, $.escape_sequence, $.interpolation)),
      token.immediate('"'),
    ),

    fstring_content: () => token.immediate(prec(1, /[^"{}\\\n]+/)),

    escape_sequence: () => token.immediate(prec(1, choice(/\\[^\n]/, '{{', '}}'))),

    interpolation: ($) => seq(
      token.immediate('{'), $._expr, optional(seq(':', $.format_spec)), '}',
    ),

    format_spec: () => token.immediate(/[^}"\n]+/),

    boolean: () => choice('true', 'false'),

    none: () => 'none',

    identifier: () => /[A-Za-z_][A-Za-z0-9_]*/,

    // '//' ate o fim da linha e bloco barra-asterisco (sem aninhar); a marca forja v2 da linha 1 e comentario comum
    comment: () => token(choice(
      seq('//', /[^\n]*/),
      seq('/*', /[^*]*\*+([^/*][^*]*\*+)*/, '/'),
    )),
  },
});
