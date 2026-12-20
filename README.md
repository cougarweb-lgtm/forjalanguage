# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** is a general-purpose compiled programming language, "the C of the AI era": errors as values, explicit memory, units of measure, value ranges, no garbage collector and a small syntax designed for AI agents. Source files use the `.fj` extension. The compiler is **written in Forja** and generates native x64 code (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 and iOS ARM64.

**Forja** é uma linguagem compilada de propósito geral, "o C da era da IA": erros como valor, memória explícita, unidades de medida, faixas de valores, sem GC e uma sintaxe pequena, pensada para agentes de IA. O compilador é **escrito em Forja** e gera código nativo x64 (`.exe`, ELF, DLL), WebAssembly, Android ARM64 e iOS.

**Website: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja in one page (English): https://forjalanguage.online/en/learn.html** — syntax, twelve complete programs with real output, command line, error codes and limits. Plain text: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Quick start / Começo rápido (Windows x64)

`bin/windows-x64/forja.exe` is a single self-contained file: standard library, language spec and runtime are embedded. No installer and no gcc needed.
O `forja.exe` é um arquivo só: biblioteca padrão, especificação e runtime vão dentro dele. Não precisa instalar nada nem ter gcc.

**Suggested install folder: `C:\DESENVOLVIMENTO\FORJA`.** Another folder works too: change the path in the commands below.
**Pasta de instalação sugerida: `C:\DESENVOLVIMENTO\FORJA`.** Pode ser outra: troque o caminho nos comandos abaixo.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Add `forja.exe` to the Windows `PATH`** (once, for your user only, no administrator), so that `forja` works in any folder:
**Coloque o `forja.exe` no `PATH` do Windows** (uma vez, só para o seu usuário, sem administrador), para o comando `forja` funcionar em qualquer pasta:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` must show `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; terminals that were already open need to be reopened. Downloaded the ZIP instead of cloning? Put its contents directly in `C:\DESENVOLVIMENTO\FORJA`. Downloaded only `forja.exe` from Releases? Save it in `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.
O `where.exe forja` deve mostrar `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; terminais que já estavam abertos precisam ser reabertos. Baixou o ZIP em vez de clonar? Coloque o conteúdo dele direto em `C:\DESENVOLVIMENTO\FORJA`. Baixou só o `forja.exe` das Releases? Salve em `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Since 0.48.0 the command line is in English (`--help`, `spec --card`, `explain`, `fix --apply`). The Portuguese spellings (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) keep working. Compiler messages are in Portuguese.
Desde a 0.48.0 a linha de comando é em inglês (`--help`, `spec --card`, `explain`, `fix --apply`). As formas em português (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) continuam valendo. As mensagens do compilador são em português.

## Syntax at a glance

Since 0.54.0 the syntax is v2.0 (Linguagem v2.0): it looks like C and PHP, but it is neither. Files without the `/* forja v2 */` marker on line 1 are v2; the marker is optional.

- Statements end with `;`. Blocks always use braces, and `if`, `while`, `for` and `switch` take their conditions in parentheses: `if (c) { }`.
- Types come first: `int n = 1;`, `str s = "a";`. Pointers are `*T`: `&x` takes the address and `*p` reads it.
- `const` never changes (at top level it needs a type); `var a = 1;` is mutable with an inferred type; `i32 n = 0;` is mutable with a type.
- Logic operators are `&&`, `||`, `!`. Bit operators are `&`, `|`, `^`, `~`, `<<`, `>>`. There is no `and`, `or` or `not`.
- Errors are values: `T ! E` is "a value or an error". Use `try` to propagate, `or_else` for a default and `switch (var r = f())` to handle both cases.
- Optional values are `?T`; the empty value is `none`.
- No implicit conversions: use `as`.
- Memory is explicit: allocate with `alloc: heap`, release with `delete`, usually through `defer`.
- Naming is enforced by the compiler: `PascalCase` types and units, `UPPER_CASE` constants, `snake_case` for the rest. Comments are `//` or `/* */`.

### Migrating from the old syntax

The old syntax (v1, used up to 0.53.0) has `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` and no semicolons; it is no longer the default. Convert a file or a whole folder with `forja migrate --syntax v2 <file|folder> --apply` (without `--apply` it only shows what would change). If the compiler reports "sintaxe antiga", run that command.

## Examples

Every example below is a complete program.

### Hello, default and named arguments

```forja
function double(int n, int times = 2): int {
    return n * times;
}

function main() {
    print("Hello, Forja!");
    print(double(21));
    print(double(7, times: 3));
}
```

### Errors as values

```forja
enum SearchError { not_found }

function find(i32 id): i32 ! SearchError {
    if (id == 0) {
        return SearchError.not_found;
    }
    return id * 10;
}

// "try" passes the error to the caller, which must return the same error type
function double_of_found(i32 id): i32 ! SearchError {
    const value = try find(id);
    return value * 2;
}

function main() {
    // "or_else" gives a default value only when there is an error
    print(find(3) or_else -1);
    print(find(0) or_else -1);

    // "switch" on a result must handle both the value and the error
    switch (var r = double_of_found(4)) {
    case i32:
        print(r);
        break;
    case SearchError:
        print("not found");
        break;
    }
}
```

### Units of measure and value ranges

```forja
unit f32 Meters;
unit f32 Seconds;
unit MetersPerSecond = Meters / Seconds;

struct Target {
    i32 health in 0..=100 = 100;
    int level in 1..<10 = 1;
}

function main() {
    const Meters distance = 10.0;
    const Seconds elapsed = 2.0;
    const MetersPerSecond speed = distance / elapsed;
    print(speed as int);

    const target = Target{health: 55, level: 9};
    print(target.health);
    print(target.level);
    // distance + elapsed is a compile error (mixed units)
    // a value outside 0..=100 stops a dev build with a runtime error
}
```

### Loops, `defer` and built-in tests

```forja
function sum_up_to(int n): int {
    var total = 0;
    for (var i = 1; i <= n; i++) {
        total += i;
    }
    return total;
}

function main() {
    // deferred calls run when the block ends, in reverse order
    defer print("end");
    defer print("almost done");
    print(sum_up_to(10));
}

// run with: forja test file.fj
test "sum from 1 to 10" {
    expect(sum_up_to(10) == 55);
}

test "sum of zero terms" {
    expect(sum_up_to(0) == 0);
}
```

### Calling C functions

```forja
foreign {
    link "msvcrt";
    function c_calloc = "calloc"(u64 n, u64 size): ?*i32;
    function c_free = "free"(rawptr p);
}

// the slice is borrowed: whoever allocated the memory releases it
function add_all([]i32 values): int {
    int total = 0;
    foreach (values as x) {
        total = total + x as int;
    }
    return total;
}

function main() {
    const i32 n = 5;
    const p = c_calloc(5, size: 4);
    var v = slice_from(p, len: n);
    for (var i = 0; i < len(v); i++) {
        v[i] = (i * i) as i32;
    }
    print(len(v));
    print(add_all(v[..]));
    c_free(p as rawptr);
}
```

### Counting words with a map

```forja
function count_words([]str words, *map[str]int total) {
    foreach (words as w) {
        insert(total, key: w, value: (get(*total, key: w) or_else 0) + 1);
    }
}

function main() {
    [6]str words = {"sun", "moon", "sun", "sea", "sun", "moon"};
    var total = make(map[str]int, alloc: heap);
    defer delete(total);
    count_words(words[..], &total);
    const [3]str order = {"sun", "moon", "sea"};
    foreach (order as name) {
        print(f"{name}={get(total, key: name) or_else 0}");
    }
}

// run with: forja test file.fj
test "count_words adds repeated words" {
    [3]str words = {"sun", "sea", "sun"};
    var total = make(map[str]int, alloc: heap);
    defer delete(total);
    count_words(words[..], &total);
    expect((get(total, key: "sun") or_else 0) == 2);
    expect(get(total, key: "moon") == none);
}
```

### Debugging with gdb

A build without `--release` keeps debug information. The full program is in [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

```forja
function square(int n): int {
    const result = n * n;
    return result;
}

function main() {
    var total = 0;
    for (var i = 1; i <= 4; i++) {
        total += square(i);
    }
    print(total);
}
```

Save it as `squares.fj`, then build it and open it in `gdb`, replacing the folder with yours:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

The executable records source paths relative to the folder of the main file, never the full path on your disk. When `gdb` starts in another folder, point it at that folder with `directory`; started inside that folder, it needs nothing. A path with spaces goes between quotes when typed inside `gdb`: `directory "C:/my projects/app"`. On Windows the build also writes `demo.pdb`, which does keep the full path for debuggers on your own machine: do not ship it. To give a program to other people, build it with `--release`.

O executável guarda os caminhos dos fontes em relação à pasta do arquivo principal, nunca o caminho completo do seu disco. Se o `gdb` for aberto em outra pasta, indique a pasta do projeto com `directory` (entre aspas, dentro do `gdb`, se tiver espaço); aberto dentro dela, não precisa de nada. No Windows o build também grava o `demo.pdb`, que mantém o caminho completo para depurar na sua máquina: não o distribua. Para entregar um programa a outra pessoa, compile com `--release`.

## Documentation / Documentação

The documents below are written in Portuguese (pt-BR); code, keywords and identifiers are ASCII.
Os documentos abaixo estão em português.

| File / Arquivo | Content / Conteúdo |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | syntax card, by topic / cartão de sintaxe por tema |
| [`language/doc/spec.txt`](language/doc/spec.txt) | language specification / especificação |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | recipes / receitas |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | examples / exemplos |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | migration notes / migração |
| [`examples/`](examples/) | small example programs / programas de exemplo |
| [`language/exemplos_libs/`](language/exemplos_libs/) | examples using libraries / exemplos com bibliotecas |

## What is here / O que tem aqui

| Path / Pasta | Content / Conteúdo |
|---|---|
| `bin/windows-x64/forja.exe` | the compiler (with `SHA256SUMS.txt`) / o compilador |
| `language/forja_fj/` | **the compiler source, written in Forja** / o código-fonte do compilador, em Forja |
| `language/doc/` | specification, syntax card, recipes / especificação, cartão, receitas |
| `language/std/`, `language/vendor/` | standard library and C library wrappers / biblioteca padrão e ligações com C |
| `examples/`, `language/exemplos_libs/` | example programs / programas de exemplo |
| `language/tests/`, `language/benchmark/` | tests and AI benchmark / testes e benchmark de IA |
| `language/semente/`, `language/semente_c/` | compiler bootstrap / bootstrap do compilador |

## Libraries and their examples / Bibliotecas e seus exemplos

The prebuilt C libraries (`.a`/`.dll`, used by `vendor:*`) and the musl C library used by Linux builds are in the **Releases** page, not in git. After cloning, run this once in PowerShell, in the repository folder:
As bibliotecas C pré-compiladas (`.a`/`.dll`, usadas por `vendor:*`) e a biblioteca C musl usada nos builds para Linux estão na página de **Releases**, não no git. Depois de clonar, rode isto uma vez no PowerShell, na pasta do repositório:

```powershell
cd C:\DESENVOLVIMENTO\FORJA
$env:PATH = "$PWD\bin\windows-x64;$env:PATH"
curl.exe -L -o forja-vendor-libs.zip https://github.com/cougarweb-lgtm/forjalanguage/releases/download/v0.50.2/forja-vendor-libs-0.50.2.zip
Expand-Archive forja-vendor-libs.zip -DestinationPath . -Force
New-Item -ItemType Junction -Path language\exemplos_libs\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs
forja run json_basico.fj
forja run shaping_basico.fj -- oraculos\dados
```

`import "vendor:..."` looks for a `vendor` folder next to the main file. That is why the junction is needed; do the same (or copy `language\vendor`) in your own project. Run the examples from inside `language\exemplos_libs`; the comment at the top of each one says how to build it and where the expected output is.
O `import "vendor:..."` procura uma pasta `vendor` ao lado do arquivo principal. Por isso a junção; faça o mesmo (ou copie `language\vendor`) no seu projeto. Rode os exemplos de dentro de `language\exemplos_libs`; o comentário no topo de cada um diz como compilar e onde está a saída esperada.

**Desktop app example (Windows x64): `language/exemplos_libs/app_desktop/`.** A complete app made of an HTML/CSS/JS window (WebView2, Bootstrap) and native Forja code with SQLite, a one-function JS bridge, an MCP server and a self-test, built into one small `.exe`: what an Electron + Node.js app does, without Node.js. It has its own `vendor` junction (same command, with `app_desktop` in the path) and a `README.txt`; the explanation, with a live demo, is at [forjalanguage.online/en/desktop.html](https://forjalanguage.online/en/desktop.html).

Native dialog boxes in the SweetAlert2 style (messages, confirmation, text, list, radio, checkbox, multiline text) come with `vendor:swal`, Windows only; example in `language/exemplos_libs/swal_basico.fj`. Since 0.50.2 the package also checks a field before closing, shows a hint inside an empty field, scrolls long messages, takes up to six buttons with your own labels and colors, and adds a close button, a timed box with a progress bar, a footer, an image, progress steps and toast notices that do not take the focus. Build the box with `swal.cartao_padrao`, set its fields and call `swal.disparar`.

**Exemplo de app desktop (Windows x64): `language/exemplos_libs/app_desktop/`.** Um app completo com janela HTML/CSS/JS (WebView2, Bootstrap) e código nativo em Forja com SQLite, uma ponte JS de uma função só, servidor MCP e autoteste, num `.exe` pequeno: o que um app Electron + Node.js faz, sem Node.js. Tem a própria junção `vendor` (o mesmo comando, com `app_desktop` no caminho) e um `README.txt`; a explicação, com demo ao vivo, está em [forjalanguage.online/en/desktop.html](https://forjalanguage.online/en/desktop.html).

Caixas de diálogo nativas no estilo SweetAlert2 (mensagens, confirmação, texto, lista, botões de opção, caixa de seleção, texto de várias linhas) vêm com `vendor:swal`, só para Windows; exemplo em `language/exemplos_libs/swal_basico.fj`. Desde a 0.50.2 o pacote também confere um campo antes de fechar, mostra uma dica dentro de campo vazio, rola mensagens longas, aceita até seis botões com rótulos e cores próprios, e traz botão de fechar, caixa com tempo e barra de progresso, rodapé, imagem, etapas de progresso e avisos toast que não tomam o foco. Monte a caixa com `swal.cartao_padrao`, defina os campos dela e chame `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Local test servers and e-mail (Python 3).** `http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local` and `mail_mime` run through a script that starts the test server for you. The TLS ones (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) need test certificates first: run `language/tests/rede/certs/gerar_certs.sh` in Git Bash (see its header). From the repository folder:
**Servidores de teste locais e e-mail (Python 3).** Esses seis exemplos rodam por um script que sobe o servidor de teste sozinho. Os que usam TLS precisam antes dos certificados de teste: rode o `gerar_certs.sh` no Git Bash (veja o cabeçalho dele). Na pasta do repositório:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` and `baixar_https` need internet. `mariadb_conexao` and `postgres_conexao` also run without a database server (they report the failed connection); to run their `.exe`, copy the DLLs listed in their comments next to it.
`rede_https` e `baixar_https` precisam de internet. `mariadb_conexao` e `postgres_conexao` rodam também sem servidor de banco (informam a falha de conexão); para rodar o `.exe` deles, copie ao lado as DLLs listadas nos comentários.

**Linux.** Build on Windows and run on Linux (here through WSL), from inside `language\exemplos_libs`:
**Linux.** Compile no Windows e rode no Linux (aqui pelo WSL), de dentro de `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Windows only today / só no Windows por enquanto: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, and the DLL of / e a DLL do `hot_reload`.

## For AI agents / Para agentes de IA

Read [`CLAUDE.md`](CLAUDE.md): it tells you where the syntax and examples are, the commands, how to rebuild the compiler, and what has not been proven yet.
Leia o [`CLAUDE.md`](CLAUDE.md): ele diz onde estão a sintaxe, os exemplos, os comandos, como recompilar o compilador e o que ainda não foi provado.

## License and AI use / Licença e uso por IA

[Apache-2.0 with the LLVM exception](LICENSE) (`Apache-2.0 WITH LLVM-exception`): you may download, use, modify and redistribute, including commercially. Programs you build with Forja are yours and can be distributed without the notices for the embedded runtime.

[Apache-2.0 com a exceção LLVM](LICENSE): você pode baixar, usar, modificar e redistribuir, inclusive comercialmente. Os programas que você compila com a Forja são seus e podem ser distribuídos sem os avisos do runtime embutido.

**Use by artificial intelligence is expressly permitted**: people and AIs (Claude, ChatGPT, Gemini, open models...) may download, read, learn from and train models on this repository, and generate Forja code, without asking. See the [`NOTICE`](NOTICE).
**Uso por inteligência artificial é expressamente permitido**: pessoas e IAs (Claude, ChatGPT, Gemini, modelos abertos...) podem baixar, ler, aprender com e treinar modelos neste repositório, e gerar código Forja, sem pedir autorização. Veja o [`NOTICE`](NOTICE).

Third-party libraries keep their own licenses: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).
Bibliotecas de terceiros mantêm as próprias licenças: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Status / Estado

Compiler **0.54.0**, language **v2.0** (the syntax above; `forja migrate` converts the old one). On Windows: `run`, `test`, `build`. The ARM64/Android and iOS targets were proven on emulators, simulators and CI, **not on real devices**. `forja.exe` is not code-signed: Windows may warn; check the SHA256. Icon: `forja build --icon app.ico` sets the icon of `.exe` and `.dll` files on Windows (key `icon` in `forja.proj`).
Compilador **0.54.0**, linguagem **v2.0** (a sintaxe acima; `forja migrate` converte a antiga). No Windows: `run`, `test`, `build`. Os alvos ARM64/Android e iOS foram provados em emuladores, simuladores e CI, **não em aparelhos reais**. O `forja.exe` não é assinado digitalmente: o Windows pode avisar; confira o SHA256. Ícone: `forja build --icon app.ico` põe o ícone no `.exe` e na `.dll` no Windows (chave `icon` no `forja.proj`).
