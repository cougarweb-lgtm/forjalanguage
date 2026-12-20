# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** é uma linguagem compilada de uso geral, "o C da era da IA": erros como valor, memória explícita, unidades de medida, intervalos de valores, sem coletor de lixo e uma sintaxe pequena, pensada para agentes de IA. Os ficheiros-fonte usam a extensão `.fj`. O compilador é **escrito em Forja** e gera código nativo x64 (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 e iOS ARM64.

**Site: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja numa só página (em inglês): https://forjalanguage.online/en/learn.html** — sintaxe, doze programas completos com saída real, linha de comandos, códigos de erro e limites. Em texto simples: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Início rápido (Windows x64)

`bin/windows-x64/forja.exe` é um único ficheiro autónomo: a biblioteca padrão, a especificação e o runtime vão dentro dele. Não é preciso instalar nada nem ter gcc.

**Pasta de instalação sugerida: `C:\DESENVOLVIMENTO\FORJA`.** Pode ser outra: altere o caminho nos comandos abaixo.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Adicione o `forja.exe` ao `PATH` do Windows** (uma vez, apenas para o seu utilizador, sem administrador), para o comando `forja` funcionar em qualquer pasta:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

O `where.exe forja` deve mostrar `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; os terminais já abertos têm de ser reabertos. Descarregou o ZIP em vez de clonar? Coloque o conteúdo diretamente em `C:\DESENVOLVIMENTO\FORJA`. Descarregou apenas o `forja.exe` das Releases? Guarde-o em `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Desde a 0.48.0, a linha de comandos está em inglês (`--help`, `spec --card`, `explain`, `fix --apply`). As formas em português (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) continuam a funcionar. As mensagens do compilador estão em português.

## Sintaxe em resumo

Desde a 0.54.0, a sintaxe é a v2.0 (Linguagem v2.0), a predefinida: parece-se com C e PHP, mas não é nem um nem outro. Os ficheiros sem a marca `/* forja v2 */` na linha 1 são v2; a marca é opcional.

- As instruções terminam em `;`. Os blocos usam sempre chavetas; `if`, `while`, `for` e `switch` levam a condição entre parênteses: `if (c) { }`.
- Os tipos vêm primeiro: `int n = 1;`, `str s = "a";`. Os apontadores são `*T`: `&x` obtém o endereço e `*p` lê-o.
- `const` nunca muda (ao nível superior exige um tipo); `var a = 1;` é mutável com tipo inferido; `i32 n = 0;` é mutável com tipo.
- Os operadores lógicos são `&&`, `||`, `!`. Os de bits são `&`, `|`, `^`, `~`, `<<`, `>>`. Não existem `and`, `or` nem `not`.
- Os erros são valores: `T ! E` significa "um valor ou um erro". Use `try` para propagar, `or_else` para um valor por omissão e `switch (var r = f())` para tratar os dois casos.
- Os valores opcionais são `?T`; o valor vazio é `none`.
- Não há conversões implícitas: use `as`.
- A memória é explícita: aloque com `alloc: heap`, liberte com `delete`, normalmente através de `defer`.
- A nomenclatura é imposta pelo compilador: tipos e unidades em `PascalCase`, constantes em `UPPER_CASE`, o resto em `snake_case`. Os comentários são `//` ou `/* */`.

### Migração da sintaxe antiga

A sintaxe antiga (v1, usada até à 0.53.0) tem `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` e sem ponto e vírgula; deixou de ser a predefinida. Converta um ficheiro ou uma pasta inteira com `forja migrate --syntax v2 <file|folder> --apply` (sem `--apply` mostra apenas o que mudaria). Se o compilador indicar "sintaxe antiga", execute esse comando.

## Exemplos

Cada exemplo abaixo é um programa completo.

### Olá, valores por omissão e argumentos nomeados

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

### Erros como valor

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

### Unidades de medida e intervalos de valores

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

### Laços, `defer` e testes incorporados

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

### Chamar funções em C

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

### Contar palavras com um mapa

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

### Depurar com gdb

Uma compilação sem `--release` mantém as informações de depuração. O programa completo está em [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Guarde-o como `squares.fj`, depois compile-o e abra-o no `gdb`, substituindo a pasta pela sua:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

O executável guarda os caminhos dos ficheiros-fonte em relação à pasta do ficheiro principal, nunca o caminho completo do seu disco. Quando o `gdb` é iniciado noutra pasta, indique a pasta do projeto com `directory`; iniciado dentro dela, não precisa de nada. Um caminho com espaços vai entre aspas quando digitado dentro do `gdb`: `directory "C:/my projects/app"`. No Windows, a compilação também grava o `demo.pdb`, que mantém o caminho completo para depurar na sua máquina: não o distribua. Para entregar um programa a outra pessoa, compile com `--release`.

## Documentação

Os documentos abaixo estão em português (pt-BR); código, palavras-chave e identificadores são ASCII.

| Ficheiro | Conteúdo |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | cartão de sintaxe por tema |
| [`language/doc/spec.txt`](language/doc/spec.txt) | especificação da linguagem |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | receitas |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | exemplos |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | notas de migração |
| [`examples/`](examples/) | pequenos programas de exemplo |
| [`language/exemplos_libs/`](language/exemplos_libs/) | exemplos com bibliotecas |

## O que há aqui

| Caminho / Pasta | Conteúdo |
|---|---|
| `bin/windows-x64/forja.exe` | o compilador (com `SHA256SUMS.txt`) |
| `language/forja_fj/` | **o código-fonte do compilador, em Forja** |
| `language/doc/` | especificação, cartão de sintaxe, receitas |
| `language/std/`, `language/vendor/` | biblioteca padrão e ligações com C |
| `examples/`, `language/exemplos_libs/` | programas de exemplo |
| `language/tests/`, `language/benchmark/` | testes e benchmark de IA |
| `language/semente/`, `language/semente_c/` | bootstrap do compilador |

## Bibliotecas e os seus exemplos

As bibliotecas C pré-compiladas (`.a`/`.dll`, usadas por `vendor:*`) e a biblioteca C musl usada nas compilações para Linux estão na página de **Releases**, não no git. Depois de clonar, execute isto uma vez no PowerShell, na pasta do repositório:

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

O `import "vendor:..."` procura uma pasta `vendor` ao lado do ficheiro principal. Por isso é preciso a junção; faça o mesmo (ou copie `language\vendor`) no seu projeto. Execute os exemplos de dentro de `language\exemplos_libs`; o comentário no topo de cada um diz como compilar e onde está a saída esperada.

**Exemplo de aplicação de secretária (Windows x64): `language/exemplos_libs/app_desktop/`.** Uma aplicação completa, feita de uma janela HTML/CSS/JS (WebView2, Bootstrap) e código Forja nativo com SQLite, uma ponte JS de uma única função, um servidor MCP e um autoteste, compilada num único `.exe` pequeno: o que faz uma aplicação Electron + Node.js, sem Node.js. Tem a sua própria junção `vendor` (o mesmo comando, com `app_desktop` no caminho) e um `README.txt`; a explicação, com uma demonstração ao vivo, está em [forjalanguage.online/pt-pt/desktop.html](https://forjalanguage.online/pt-pt/desktop.html).

Caixas de diálogo nativas ao estilo do SweetAlert2 (mensagens, confirmação, texto, lista, botões de opção, caixa de verificação, texto de várias linhas) vêm com `vendor:swal`, apenas Windows; exemplo em `language/exemplos_libs/swal_basico.fj`. Desde a 0.50.2, o pacote também verifica um campo antes de fechar, mostra uma sugestão dentro de um campo vazio, faz scroll em mensagens longas, aceita até seis botões com rótulos e cores próprios, e acrescenta um botão de fechar, uma caixa temporizada com barra de progresso, um rodapé, uma imagem, passos de progresso e avisos toast que não tomam o foco. Monta a caixa com `swal.cartao_padrao`, define os seus campos e chama `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Servidores de teste locais e e-mail (Python 3).** Estes seis exemplos correm através de um script que inicia o servidor de teste por si. Os que usam TLS precisam antes dos certificados de teste: execute `language/tests/rede/certs/gerar_certs.sh` no Git Bash (veja o cabeçalho dele). Na pasta do repositório:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` e `baixar_https` precisam de internet. `mariadb_conexao` e `postgres_conexao` também correm sem servidor de base de dados (informam a falha de ligação); para executar o `.exe` deles, copie para o lado as DLLs listadas nos comentários.

**Linux.** Compile no Windows e execute no Linux (aqui pelo WSL), de dentro de `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Só no Windows, por enquanto: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, e a DLL do `hot_reload`.

## Para agentes de IA

Leia o [`CLAUDE.md`](CLAUDE.md): ele indica onde estão a sintaxe e os exemplos, os comandos, como recompilar o compilador e o que ainda não foi provado.

## Licença e uso por IA

[Apache-2.0 com a exceção LLVM](LICENSE) (`Apache-2.0 WITH LLVM-exception`): pode transferir, usar, modificar e redistribuir, inclusive comercialmente. Os programas que compila com a Forja são seus e podem ser distribuídos sem os avisos do runtime embutido.

**O uso por inteligência artificial é expressamente permitido**: pessoas e IAs (Claude, ChatGPT, Gemini, modelos abertos...) podem transferir, ler, aprender com e treinar modelos neste repositório, e gerar código Forja, sem pedir autorização. Veja o [`NOTICE`](NOTICE).

Bibliotecas de terceiros mantêm as próprias licenças: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Estado

Compilador **0.54.0**, linguagem **v2.0**. No Windows: `run`, `test`, `build`. Os alvos ARM64/Android e iOS foram provados em emuladores, simuladores e CI, **não em aparelhos reais**. O `forja.exe` não é assinado digitalmente: o Windows pode avisar; confira o SHA256. Ícone: `forja build --icon app.ico` define o ícone do `.exe` e da `.dll` no Windows (chave `icon` no `forja.proj`).
