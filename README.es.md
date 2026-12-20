# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** es un lenguaje compilado de propósito general, "el C de la era de la IA": errores como valor, memoria explícita, unidades de medida, rangos de valores, sin recolector de basura y una sintaxis pequeña pensada para agentes de IA. Los archivos fuente usan la extensión `.fj`. El compilador está **escrito en Forja** y genera código nativo x64 (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 e iOS ARM64.

**Sitio web: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja en una sola página (en inglés): https://forjalanguage.online/en/learn.html** — sintaxis, doce programas completos con salida real, línea de comandos, códigos de error y límites. En texto plano: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Inicio rápido (Windows x64)

`bin/windows-x64/forja.exe` es un único archivo autocontenido: la biblioteca estándar, la especificación y el runtime van dentro de él. No hace falta instalar nada ni tener gcc.

**Carpeta de instalación sugerida: `C:\DESENVOLVIMENTO\FORJA`.** Puede ser otra: cambie la ruta en los comandos de abajo.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Añada `forja.exe` al `PATH` de Windows** (una sola vez, solo para su usuario, sin administrador), para que `forja` funcione en cualquier carpeta:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` debe mostrar `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; las terminales que ya estaban abiertas deben abrirse de nuevo. ¿Descargó el ZIP en lugar de clonar? Ponga su contenido directamente en `C:\DESENVOLVIMENTO\FORJA`. ¿Descargó solo `forja.exe` de Releases? Guárdelo en `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Desde la 0.48.0, la línea de comandos está en inglés (`--help`, `spec --card`, `explain`, `fix --apply`). Las formas en portugués (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) siguen funcionando. Los mensajes del compilador están en portugués.

## Sintaxis de un vistazo

Desde la 0.54.0 la sintaxis es v2.0 (Linguagem v2.0), el estándar: se parece a C y a PHP, pero no es ni lo uno ni lo otro. Los archivos sin la marca `/* forja v2 */` en la línea 1 son v2; la marca es opcional.

- Las instrucciones terminan en `;`. Los bloques usan siempre llaves; `if`, `while`, `for` y `switch` llevan la condición entre paréntesis: `if (c) { }`.
- Los tipos van primero: `int n = 1;`, `str s = "a";`. Los punteros son `*T`: `&x` toma la dirección y `*p` la lee.
- `const` nunca cambia (a nivel superior necesita tipo); `var a = 1;` es mutable con tipo inferido; `i32 n = 0;` es mutable con tipo.
- Los operadores lógicos son `&&`, `||`, `!`. Los de bits son `&`, `|`, `^`, `~`, `<<`, `>>`. No existen `and`, `or` ni `not`.
- Los errores son valores: `T ! E` significa "un valor o un error". Usa `try` para propagar, `or_else` para un valor por defecto y `switch (var r = f())` para tratar ambos casos.
- Los valores opcionales son `?T`; el valor vacío es `none`.
- No hay conversiones implícitas: usa `as`.
- La memoria es explícita: reserva con `alloc: heap`, libera con `delete`, normalmente a través de `defer`.
- La nomenclatura la impone el compilador: tipos y unidades en `PascalCase`, constantes en `UPPER_CASE`, el resto en `snake_case`. Los comentarios son `//` o `/* */`.

### Migración desde la sintaxis antigua

La sintaxis antigua (v1, usada hasta la 0.53.0) tiene `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` y sin punto y coma; ya no es la predeterminada. Convierte un archivo o una carpeta entera con `forja migrate --syntax v2 <file|folder> --apply` (sin `--apply` solo muestra lo que cambiaría). Si el compilador informa "sintaxe antiga", ejecuta ese comando.

## Ejemplos

Cada ejemplo siguiente es un programa completo.

### Hola, valores por defecto y argumentos con nombre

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

### Errores como valor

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

### Unidades de medida y rangos de valores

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

### Bucles, `defer` y pruebas integradas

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

### Llamar funciones de C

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

### Contar palabras con un mapa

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

### Depurar con gdb

Una compilación sin `--release` conserva la información de depuración. El programa completo está en [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Guárdalo como `squares.fj`, luego compílalo y ábrelo en `gdb`, cambiando la carpeta por la tuya:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

El ejecutable guarda las rutas de los archivos fuente relativas a la carpeta del archivo principal, nunca la ruta completa de tu disco. Si `gdb` se abre en otra carpeta, indica la carpeta del proyecto con `directory`; abierto dentro de ella, no necesita nada. Una ruta con espacios va entre comillas cuando se escribe dentro de `gdb`: `directory "C:/my projects/app"`. En Windows, la compilación también escribe `demo.pdb`, que conserva la ruta completa para depurar en tu propia máquina: no lo distribuyas. Para entregar un programa a otra persona, compílalo con `--release`.

## Documentación

Los documentos siguientes están en portugués (pt-BR); el código, las palabras clave y los identificadores son ASCII.

| Archivo | Contenido |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | tarjeta de sintaxis por tema |
| [`language/doc/spec.txt`](language/doc/spec.txt) | especificación del lenguaje |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | recetas |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | ejemplos |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | notas de migración |
| [`examples/`](examples/) | pequeños programas de ejemplo |
| [`language/exemplos_libs/`](language/exemplos_libs/) | ejemplos con bibliotecas |

## Qué hay aquí

| Ruta / Carpeta | Contenido |
|---|---|
| `bin/windows-x64/forja.exe` | el compilador (con `SHA256SUMS.txt`) |
| `language/forja_fj/` | **el código fuente del compilador, escrito en Forja** |
| `language/doc/` | especificación, tarjeta de sintaxis, recetas |
| `language/std/`, `language/vendor/` | biblioteca estándar y envoltorios de bibliotecas C |
| `examples/`, `language/exemplos_libs/` | programas de ejemplo |
| `language/tests/`, `language/benchmark/` | pruebas y benchmark de IA |
| `language/semente/`, `language/semente_c/` | bootstrap del compilador |

## Bibliotecas y sus ejemplos

Las bibliotecas C precompiladas (`.a`/`.dll`, usadas por `vendor:*`) y la biblioteca C musl que usan las compilaciones para Linux están en la página de **Releases**, no en git. Después de clonar, ejecuta esto una vez en PowerShell, en la carpeta del repositorio:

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

`import "vendor:..."` busca una carpeta `vendor` junto al archivo principal. Por eso hace falta la unión; haz lo mismo (o copia `language\vendor`) en tu proyecto. Ejecuta los ejemplos desde dentro de `language\exemplos_libs`; el comentario al inicio de cada uno indica cómo compilarlo y dónde está la salida esperada.

**Ejemplo de app de escritorio (Windows x64): `language/exemplos_libs/app_desktop/`.** Una app completa formada por una ventana HTML/CSS/JS (WebView2, Bootstrap) y código nativo de Forja con SQLite, un puente JS de una sola función, un servidor MCP y una autoprueba, compilada en un único `.exe` pequeño: lo que hace una app de Electron + Node.js, sin Node.js. Tiene su propia unión `vendor` (el mismo comando, con `app_desktop` en la ruta) y un `README.txt`; la explicación, con una demo en vivo, está en [forjalanguage.online/es/desktop.html](https://forjalanguage.online/es/desktop.html).

Los cuadros de diálogo nativos al estilo SweetAlert2 (mensajes, confirmación, texto, lista, opciones, casilla, texto de varias líneas) vienen con `vendor:swal`, solo en Windows; ejemplo en `language/exemplos_libs/swal_basico.fj`. Desde la 0.50.2 el paquete también valida un campo antes de cerrar, muestra una pista dentro de un campo vacío, desplaza los mensajes largos, admite hasta seis botones con etiquetas y colores propios, y añade un botón de cerrar, un cuadro temporizado con barra de progreso, un pie, una imagen, pasos de progreso y avisos toast que no toman el foco. Construye el cuadro con `swal.cartao_padrao`, define sus campos y llama a `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Servidores de prueba locales y correo electrónico (Python 3).** Estos seis ejemplos se ejecutan mediante un script que inicia el servidor de prueba por ti. Los que usan TLS necesitan antes los certificados de prueba: ejecuta `language/tests/rede/certs/gerar_certs.sh` en Git Bash (consulta su cabecera). Desde la carpeta del repositorio:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` y `baixar_https` necesitan internet. `mariadb_conexao` y `postgres_conexao` también funcionan sin servidor de base de datos (informan el fallo de conexión); para ejecutar su `.exe`, copia junto a él las DLL listadas en los comentarios.

**Linux.** Compila en Windows y ejecuta en Linux (aquí mediante WSL), desde dentro de `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Solo en Windows por ahora: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, y la DLL de `hot_reload`.

## Para agentes de IA

Lee [`CLAUDE.md`](CLAUDE.md): indica dónde están la sintaxis y los ejemplos, los comandos, cómo recompilar el compilador y qué aún no está probado.

## Licencia y uso por IA

[Apache-2.0 con la excepción LLVM](LICENSE) (`Apache-2.0 WITH LLVM-exception`): puedes descargar, usar, modificar y redistribuir, incluso comercialmente. Los programas que compilas con Forja son tuyos y pueden distribuirse sin los avisos del runtime integrado.

**El uso por inteligencia artificial está expresamente permitido**: personas e IAs (Claude, ChatGPT, Gemini, modelos abiertos...) pueden descargar, leer, aprender de y entrenar modelos con este repositorio, y generar código Forja, sin pedir autorización. Consulta el [`NOTICE`](NOTICE).

Las bibliotecas de terceros mantienen sus propias licencias: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Estado

Compilador **0.54.0**, lenguaje **v2.0**. En Windows: `run`, `test`, `build`. Los objetivos ARM64/Android e iOS se probaron en emuladores, simuladores y CI, **no en dispositivos reales**. `forja.exe` no está firmado digitalmente: Windows puede avisar; verifica el SHA256. Icono: `forja build --icon app.ico` pone el icono en los `.exe` y `.dll` de Windows (clave `icon` en `forja.proj`).
