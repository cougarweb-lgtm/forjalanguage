; tags.scm - definicoes e referencias da Forja v2 (padrao tree-sitter tags: @definition.* / @reference.*, @name).
; Versao 1.0.0 (acompanha grammar.js 1.0.0: function_declaration e foreign_function no lugar de proc_declaration e foreign_proc).
; O CodeGraph caseiro (indexador.py) NAO le este arquivo: usa os mesmos nos por TS_TIPOS_DEFINICAO["forja"]
; (campo name) e TS_TIPOS_CHAMADA["forja"] (campo function). Mantenha os dois alinhados.

(function_declaration name: (identifier) @name) @definition.function
(foreign_function name: (identifier) @name) @definition.function
(struct_declaration name: (type_identifier) @name) @definition.class
(enum_declaration name: (type_identifier) @name) @definition.type
(union_declaration name: (type_identifier) @name) @definition.type
(const_declaration name: (identifier) @name) @definition.constant
(unit_declaration name: (identifier) @name) @definition.type
(test_declaration name: (string) @name) @definition.function

(call_expression function: (identifier) @name) @reference.call
(type_identifier) @name @reference.type
