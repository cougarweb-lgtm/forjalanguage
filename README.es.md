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

- Una instrucción por línea; los bloques usan siempre llaves; sin punto y coma; sin paréntesis alrededor de las condiciones de `if` / `while` / `for`.
- `let` es inmutable, `var` es mutable, `const` requiere un tipo.
- Los operadores lógicos son `and`, `or`, `not`. No existen `&&`, `||` ni `!`.
- Los errores son valores: `T ! E` significa "un valor o un error". Usa `try` para propagar, `or_else` para un valor por defecto y `switch` para tratar ambos casos.
- Los valores opcionales son `?T`; el valor vacío es `none`.
- No hay conversiones implícitas: usa `as`.
- La memoria es explícita: reserva con `alloc = heap`, libera con `delete`, normalmente a través de `defer`.
- La nomenclatura la impone el compilador: tipos y unidades en `PascalCase`, constantes en `UPPER_CASE`, el resto en `snake_case`. Los comentarios son solo `//`.

## Ejemplos

Cada ejemplo siguiente es un programa completo.

### Hola, valores por defecto y argumentos con nombre

```forja
proc double(n: int, times: int = 2) -> int {
    return n * times
}

proc main() {
    print("Hello, Forja!")
    print(double(21))
    print(double(7, times = 3))
}
```

### Errores como valor

```forja
enum SearchError { not_found }

proc find(id: i32) -> i32 ! SearchError {
    if id == 0 {
        return SearchError.not_found
    }
    return id * 10
}

// "try" passes the error to the caller, which must return the same error type
proc double_of_found(id: i32) -> i32 ! SearchError {
    let value = try find(id)
    return value * 2
}

proc main() {
    // "or_else" gives a default value only when there is an error
    print(find(3) or_else -1)
    print(find(0) or_else -1)

    // "switch" on a result must handle both the value and the error
    switch r in double_of_found(4) {
    case i32:
        print(r)
    case SearchError:
        print("not found")
    }
}
```

### Unidades de medida y rangos de valores

```forja
unit Meters: f32
unit Seconds: f32
unit MetersPerSecond = Meters / Seconds

struct Target {
    health: i32 in 0..=100 = 100
    level: int in 1..<10 = 1
}

proc main() {
    let distance: Meters = 10.0
    let elapsed: Seconds = 2.0
    let speed: MetersPerSecond = distance / elapsed
    print(speed as int)

    let target = Target{health = 55, level = 9}
    print(target.health)
    print(target.level)
    // distance + elapsed is a compile error (mixed units)
    // a value outside 0..=100 stops a dev build with a runtime error
}
```

### Bucles, `defer` y pruebas integradas

```forja
proc sum_up_to(n: int) -> int {
    var total = 0
    for i in 1..=n {
        total += i
    }
    return total
}

proc main() {
    // deferred calls run when the block ends, in reverse order
    defer print("end")
    defer print("almost done")
    print(sum_up_to(10))
}

// run with: forja test file.fj
test "sum from 1 to 10" {
    expect(sum_up_to(10) == 55)
}

test "sum of zero terms" {
    expect(sum_up_to(0) == 0)
}
```

### Llamar funciones de C

```forja
foreign {
    link "msvcrt"
    proc c_calloc = "calloc"(n: u64, size: u64) -> ?^i32
    proc c_free = "free"(p: rawptr)
}

// the slice is borrowed: whoever allocated the memory releases it
proc add_all(values: []i32) -> int {
    var total: int = 0
    for x in values {
        total = total + x as int
    }
    return total
}

proc main() {
    let n: i32 = 5
    let p = c_calloc(5, size = 4)
    var v = slice_from(p, len = n)
    for i in 0..<len(v) {
        v[i] = (i * i) as i32
    }
    print(len(v))
    print(add_all(v[..]))
    c_free(p as rawptr)
}
```

### Contar palabras con un mapa

```forja
proc count_words(words: []str, total: ^map[str]int) {
    for w in words {
        insert(total, key = w, value = (get(total^, key = w) or_else 0) + 1)
    }
}

proc main() {
    var words: [6]str = {"sun", "moon", "sun", "sea", "sun", "moon"}
    var total = make(map[str]int, alloc = heap)
    defer delete(total)
    count_words(words[..], &total)
    let order: [3]str = {"sun", "moon", "sea"}
    for name in order {
        print(f"{name}={get(total, key = name) or_else 0}")
    }
}

// run with: forja test file.fj
test "count_words adds repeated words" {
    var words: [3]str = {"sun", "sea", "sun"}
    var total = make(map[str]int, alloc = heap)
    defer delete(total)
    count_words(words[..], &total)
    expect((get(total, key = "sun") or_else 0) == 2)
    expect(get(total, key = "moon") == none)
}
```

### Depurar con gdb

Una compilación sin `--release` conserva la información de depuración. El programa completo está en [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

```forja
proc square(n: int) -> int {
    let result = n * n
    return result
}

proc main() {
    var total = 0
    for i in 1..=4 {
        total += square(i)
    }
    print(total)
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

Compilador **0.50.2**, lenguaje **v1.14**. En Windows: `run`, `test`, `build`. Los objetivos ARM64/Android e iOS se probaron en emuladores, simuladores y CI, **no en dispositivos reales**. `forja.exe` no está firmado digitalmente: Windows puede avisar; verifica el SHA256. Icono: `forja build --icon app.ico` pone el icono en los `.exe` y `.dll` de Windows (clave `icon` en `forja.proj`).
