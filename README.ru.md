# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** — компилируемый язык программирования общего назначения, «C эпохи ИИ»: ошибки как значения, явная память, единицы измерения, диапазоны значений, без сборщика мусора и с небольшим синтаксисом, созданным для агентов ИИ. Исходные файлы имеют расширение `.fj`. Компилятор **написан на Forja** и генерирует нативный код x64 (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 и iOS ARM64.

**Сайт: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja на одной странице (на английском): https://forjalanguage.online/en/learn.html** — синтаксис, двенадцать полных программ с реальным выводом, командная строка, коды ошибок и ограничения. Текст в простом формате: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Быстрый старт (Windows x64)

`bin/windows-x64/forja.exe` — один самодостаточный файл: стандартная библиотека, спецификация и runtime встроены в него. Установка не нужна, и gcc тоже не нужен.

**Рекомендуемая папка установки: `C:\DESENVOLVIMENTO\FORJA`.** Можно выбрать другую: тогда замените путь в командах ниже.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Добавьте `forja.exe` в `PATH` Windows** (один раз, только для вашего пользователя, без прав администратора), чтобы команда `forja` работала из любой папки:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` должна показать `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; уже открытые терминалы нужно открыть заново. Скачали ZIP вместо клонирования? Поместите его содержимое прямо в `C:\DESENVOLVIMENTO\FORJA`. Скачали из Releases только `forja.exe`? Сохраните его в `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Начиная с 0.48.0 командная строка на английском (`--help`, `spec --card`, `explain`, `fix --apply`). Формы на португальском (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) продолжают работать. Сообщения компилятора выводятся на португальском языке.

## Синтаксис в двух словах

Начиная с 0.54.0 синтаксис — v2.0 (Linguagem v2.0), он по умолчанию: похож на C и PHP, но не является ни тем, ни другим. Файлы без метки `/* forja v2 */` в первой строке — это v2; метка необязательна.

- Операторы заканчиваются `;`. Блоки всегда в фигурных скобках; условия `if`, `while`, `for` и `switch` записываются в круглых скобках: `if (c) { }`.
- Типы пишутся первыми: `int n = 1;`, `str s = "a";`. Указатели — `*T`: `&x` берёт адрес, `*p` читает его.
- `const` никогда не меняется (на верхнем уровне нужен тип); `var a = 1;` — изменяемая переменная с выводом типа; `i32 n = 0;` — изменяемая с типом.
- Логические операторы: `&&`, `||`, `!`. Битовые: `&`, `|`, `^`, `~`, `<<`, `>>`. Нет `and`, `or` и `not`.
- Ошибки — это значения: `T ! E` означает «значение или ошибка». Используйте `try`, чтобы передать ошибку дальше, `or_else` для значения по умолчанию и `switch (var r = f())`, чтобы обработать оба случая.
- Опциональные значения — `?T`; пустое значение — `none`.
- Неявных преобразований нет: используйте `as`.
- Память явная: выделяйте через `alloc: heap`, освобождайте через `delete`, обычно через `defer`.
- Именование проверяет компилятор: `PascalCase` для типов и единиц, `UPPER_CASE` для констант, `snake_case` для остального. Комментарии — `//` или `/* */`.

### Миграция со старого синтаксиса

Старый синтаксис (v1, использовался до 0.53.0) содержит `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` и не использует точки с запятой; он больше не по умолчанию. Конвертируйте файл или всю папку командой `forja migrate --syntax v2 <file|folder> --apply` (без `--apply` команда только показывает, что изменилось бы). Если компилятор выводит «sintaxe antiga», выполните эту команду.

## Примеры

Каждый пример ниже — полная программа.

### Привет, значения по умолчанию и именованные аргументы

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

### Ошибки как значения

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

### Единицы измерения и диапазоны значений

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

### Циклы, `defer` и встроенные тесты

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

### Вызов функций C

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

### Подсчёт слов с map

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

### Отладка с gdb

Сборка без `--release` сохраняет отладочную информацию. Полная программа — в [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Сохраните как `squares.fj`, соберите и откройте в `gdb`, заменив папку на свою:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

Исполняемый файл хранит пути к исходникам относительно папки главного файла, никогда не полный путь на вашем диске. Если `gdb` открыт в другой папке, укажите папку проекта командой `directory`; открытый внутри неё, он ничего не требует. Путь с пробелами берётся в кавычки при вводе в `gdb`: `directory "C:/my projects/app"`. В Windows сборка также создаёт `demo.pdb`, который сохраняет полный путь для отладки на вашем компьютере: не распространяйте его. Чтобы передать программу другим людям, собирайте её с `--release`.

## Документация

Документы ниже написаны на португальском (pt-BR); код, ключевые слова и идентификаторы — в ASCII.

| Файл | Содержимое |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | карточка синтаксиса по темам |
| [`language/doc/spec.txt`](language/doc/spec.txt) | спецификация языка |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | рецепты |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | примеры |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | заметки о миграции |
| [`examples/`](examples/) | небольшие программы-примеры |
| [`language/exemplos_libs/`](language/exemplos_libs/) | примеры с библиотеками |

## Что здесь есть

| Путь | Содержимое |
|---|---|
| `bin/windows-x64/forja.exe` | компилятор (вместе с `SHA256SUMS.txt`) |
| `language/forja_fj/` | **исходный код компилятора, написанный на Forja** |
| `language/doc/` | спецификация, карточка синтаксиса, рецепты |
| `language/std/`, `language/vendor/` | стандартная библиотека и обёртки к C |
| `examples/`, `language/exemplos_libs/` | программы-примеры |
| `language/tests/`, `language/benchmark/` | тесты и бенчмарк ИИ |
| `language/semente/`, `language/semente_c/` | bootstrap компилятора |

## Библиотеки и их примеры

Готовые библиотеки C (`.a`/`.dll`, используемые `vendor:*`) и библиотека C musl, которую используют сборки для Linux, лежат на странице **Releases**, а не в git. После клонирования выполните один раз в PowerShell, в папке репозитория:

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

`import "vendor:..."` ищет папку `vendor` рядом с главным файлом. Поэтому нужна junction; сделайте то же (или скопируйте `language\vendor`) в своём проекте. Запускайте примеры изнутри `language\exemplos_libs`; комментарий в начале каждого файла говорит, как его собрать и где находится ожидаемый вывод.

**Пример настольного приложения (Windows x64): `language/exemplos_libs/app_desktop/`.** Полное приложение из окна HTML/CSS/JS (WebView2, Bootstrap) и нативного кода на Forja с SQLite, JS-мостом из одной функции, сервером MCP и самопроверкой, собранное в один небольшой `.exe`: то, что делает приложение на Electron + Node.js, но без Node.js. У него есть собственная junction `vendor` (та же команда, с `app_desktop` в пути) и `README.txt`; объяснение с живой демонстрацией находится по адресу [forjalanguage.online/ru/desktop.html](https://forjalanguage.online/ru/desktop.html).

Нативные диалоговые окна в стиле SweetAlert2 (сообщения, подтверждение, текст, список, переключатели, флажок, многострочный текст) входят в `vendor:swal`, только для Windows; пример в `language/exemplos_libs/swal_basico.fj`. Начиная с 0.50.2 пакет также проверяет поле перед закрытием, показывает подсказку внутри пустого поля, прокручивает длинные сообщения, принимает до шести кнопок со своими надписями и цветами, а также добавляет кнопку закрытия, окно с таймером и полосой прогресса, нижний колонтитул, изображение, шаги прогресса и всплывающие уведомления toast, которые не забирают фокус. Создайте окно через `swal.cartao_padrao`, задайте его поля и вызовите `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Локальные тестовые серверы и e-mail (Python 3).** Эти шесть примеров (`http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local` и `mail_mime`) работают через скрипт, который сам запускает тестовый сервер. Примерам с TLS (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) сначала нужны тестовые сертификаты: запустите `language/tests/rede/certs/gerar_certs.sh` в Git Bash (см. его заголовок). Из папки репозитория:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` и `baixar_https` требуют интернета. `mariadb_conexao` и `postgres_conexao` работают и без сервера базы данных (они сообщают о неудачном подключении); чтобы запустить их `.exe`, скопируйте рядом DLL, перечисленные в комментариях.

**Linux.** Собирайте в Windows и запускайте в Linux (здесь через WSL), изнутри `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Пока только в Windows: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, а также DLL `hot_reload`.

## Для агентов ИИ

Прочитайте [`CLAUDE.md`](CLAUDE.md): там указано, где находятся синтаксис и примеры, команды, как пересобрать компилятор и что ещё не доказано.

## Лицензия и использование ИИ

[Apache-2.0 с исключением LLVM](LICENSE) (`Apache-2.0 WITH LLVM-exception`): вы можете скачивать, использовать, изменять и распространять, в том числе в коммерческих целях. Программы, которые вы собираете с Forja, принадлежат вам и могут распространяться без уведомлений о встроенном runtime.

**Использование искусственным интеллектом прямо разрешено**: люди и ИИ (Claude, ChatGPT, Gemini, открытые модели…) могут скачивать, читать, обучаться на этом репозитории и обучать на нём модели, а также генерировать код на Forja без запроса разрешения. См. [`NOTICE`](NOTICE).

Сторонние библиотеки сохраняют свои лицензии: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Состояние

Компилятор **0.54.0**, язык **v2.0**. В Windows работают `run`, `test`, `build`. Цели ARM64/Android и iOS проверены на эмуляторах, симуляторах и в CI, **но не на реальных устройствах**. `forja.exe` не имеет цифровой подписи: Windows может предупредить; проверьте SHA256. Значок: `forja build --icon app.ico` задаёт значок для `.exe` и `.dll` в Windows (ключ `icon` в `forja.proj`).
