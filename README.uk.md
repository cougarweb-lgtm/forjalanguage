# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** — компільована мова програмування загального призначення, «C епохи ШІ»: помилки як значення, явна пам’ять, одиниці виміру, діапазони значень, без збирача сміття та з невеликим синтаксисом, створеним для ШІ-агентів. Вихідні файли мають розширення `.fj`. Компілятор **написано на Forja** і він генерує нативний код x64 (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 та iOS ARM64.

**Сайт: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja на одній сторінці (англійською): https://forjalanguage.online/en/learn.html** — синтаксис, дванадцять повних програм із реальним виводом, командний рядок, коди помилок і обмеження. Текст у простому форматі: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Швидкий старт (Windows x64)

`bin/windows-x64/forja.exe` — один самодостатній файл: стандартна бібліотека, специфікація та runtime вбудовані в нього. Встановлювати нічого не треба, і gcc теж не потрібен.

**Рекомендована папка встановлення: `C:\DESENVOLVIMENTO\FORJA`.** Можна обрати іншу: тоді замініть шлях у командах нижче.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Додайте `forja.exe` до `PATH` Windows** (один раз, лише для вашого користувача, без прав адміністратора), щоб команда `forja` працювала з будь-якої папки:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` має показати `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; уже відкриті термінали потрібно відкрити знову. Завантажили ZIP замість клонування? Покладіть його вміст прямо в `C:\DESENVOLVIMENTO\FORJA`. Завантажили з Releases лише `forja.exe`? Збережіть його в `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Починаючи з 0.48.0, командний рядок англійською (`--help`, `spec --card`, `explain`, `fix --apply`). Форми португальською (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) і далі працюють. Повідомлення компілятора виводяться португальською мовою.

## Синтаксис коротко

- Один оператор на рядок, блоки завжди в фігурних дужках, без крапок з комою і без дужок навколо умов `if` / `while` / `for`.
- `let` — незмінна змінна, `var` — змінна, `const` вимагає вказати тип.
- Логічні оператори: `and`, `or`, `not`. Немає `&&`, `||` і `!`.
- Помилки — це значення: `T ! E` означає «значення або помилка». Використовуйте `try`, щоб передати помилку далі, `or_else` для значення за замовчуванням і `switch`, щоб обробити обидва випадки.
- Опційні значення — `?T`; порожнє значення — `none`.
- Неявних перетворень немає: використовуйте `as`.
- Пам’ять явна: виділяйте через `alloc = heap`, звільняйте через `delete`, зазвичай через `defer`.
- Іменування перевіряє компілятор: `PascalCase` для типів і одиниць, `UPPER_CASE` для констант, `snake_case` для решти. Коментарі лише `//`.

## Приклади

Кожен приклад нижче — повна програма.

### Привіт, значення за замовчуванням і іменовані аргументи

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

### Помилки як значення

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

### Одиниці виміру та діапазони значень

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

### Цикли, `defer` і вбудовані тести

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

### Виклик функцій C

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

### Підрахунок слів за допомогою map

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

### Налагодження з gdb

Збірка без `--release` зберігає налагоджувальну інформацію. Повна програма — у [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Збережіть як `squares.fj`, зберіть і відкрийте в `gdb`, замінивши теку на свою:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

Виконуваний файл зберігає шляхи до вихідних кодів відносно теки головного файлу, ніколи не повний шлях на вашому диску. Якщо `gdb` відкрито в іншій теці, вкажіть теку проєкту командою `directory`; відкритий усередині неї, він нічого не потребує. Шлях із пробілами береться в лапки, коли його вводять у `gdb`: `directory "C:/my projects/app"`. У Windows збірка також створює `demo.pdb`, який зберігає повний шлях для налагодження на вашому комп’ютері: не поширюйте його. Щоб передати програму іншим людям, збирайте її з `--release`.

## Документація

Документи нижче написані португальською (pt-BR); код, ключові слова та ідентифікатори — в ASCII.

| Файл | Вміст |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | картка синтаксису за темами |
| [`language/doc/spec.txt`](language/doc/spec.txt) | специфікація мови |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | рецепти |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | приклади |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | нотатки щодо міграції |
| [`examples/`](examples/) | невеликі програми-приклади |
| [`language/exemplos_libs/`](language/exemplos_libs/) | приклади з бібліотеками |

## Що тут є

| Шлях | Вміст |
|---|---|
| `bin/windows-x64/forja.exe` | компілятор (разом із `SHA256SUMS.txt`) |
| `language/forja_fj/` | **вихідний код компілятора, написаний на Forja** |
| `language/doc/` | специфікація, картка синтаксису, рецепти |
| `language/std/`, `language/vendor/` | стандартна бібліотека та обгортки для C |
| `examples/`, `language/exemplos_libs/` | програми-приклади |
| `language/tests/`, `language/benchmark/` | тести та бенчмарк ШІ |
| `language/semente/`, `language/semente_c/` | bootstrap компілятора |

## Бібліотеки та їхні приклади

Готові бібліотеки C (`.a`/`.dll`, які використовує `vendor:*`) і бібліотека C musl, яку використовують збірки для Linux, містяться на сторінці **Releases**, а не в git. Після клонування виконайте один раз у PowerShell, у теці репозиторію:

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

`import "vendor:..."` шукає теку `vendor` поруч із головним файлом. Тому потрібна junction; зробіть те саме (або скопіюйте `language\vendor`) у своєму проєкті. Запускайте приклади з `language\exemplos_libs`; коментар на початку кожного з них пояснює, як його зібрати і де очікуваний вивід.

**Приклад настільного застосунку (Windows x64): `language/exemplos_libs/app_desktop/`.** Повний застосунок із вікна HTML/CSS/JS (WebView2, Bootstrap) і нативного коду Forja з SQLite, JS-мостом з однієї функції, сервером MCP та самоперевіркою, зібраний в один невеликий `.exe`: те, що робить застосунок на Electron + Node.js, але без Node.js. Має власну junction `vendor` (та сама команда, з `app_desktop` у шляху) і `README.txt`; пояснення з живою демонстрацією є на [forjalanguage.online/uk/desktop.html](https://forjalanguage.online/uk/desktop.html).

Нативні діалогові вікна в стилі SweetAlert2 (повідомлення, підтвердження, текст, список, перемикачі, прапорець, багаторядковий текст) є в `vendor:swal`, лише для Windows; приклад у `language/exemplos_libs/swal_basico.fj`. Починаючи з 0.50.2, пакет також перевіряє поле перед закриттям, показує підказку всередині порожнього поля, прокручує довгі повідомлення, приймає до шести кнопок із власними написами та кольорами, а також додає кнопку закриття, вікно з таймером і смугою прогресу, нижній колонтитул, зображення, кроки прогресу та спливаючі сповіщення toast, які не забирають фокус. Створіть вікно через `swal.cartao_padrao`, задайте його поля і викличте `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Локальні тестові сервери та e-mail (Python 3).** Ці шість прикладів (`http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local` і `mail_mime`) працюють через скрипт, який сам запускає тестовий сервер. Прикладам із TLS (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) спершу потрібні тестові сертифікати: запустіть `language/tests/rede/certs/gerar_certs.sh` у Git Bash (див. його заголовок). З теки репозиторію:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` і `baixar_https` потребують інтернету. `mariadb_conexao` і `postgres_conexao` працюють і без сервера бази даних (вони повідомляють про невдале з’єднання); щоб запустити їхні `.exe`, скопіюйте поруч DLL, перелічені в коментарях.

**Linux.** Збирайте у Windows і запускайте в Linux (тут через WSL), зсередини `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Поки що лише у Windows: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, а також DLL `hot_reload`.

## Для агентів ШІ

Прочитайте [`CLAUDE.md`](CLAUDE.md): там сказано, де синтаксис і приклади, команди, як перезібрати компілятор і що ще не доведено.

## Ліцензія та використання ШІ

[Apache-2.0 з винятком LLVM](LICENSE) (`Apache-2.0 WITH LLVM-exception`): ви можете завантажувати, використовувати, змінювати й поширювати, зокрема комерційно. Програми, які ви збираєте з Forja, належать вам і можуть поширюватися без повідомлень про вбудований runtime.

**Використання штучним інтелектом прямо дозволено**: люди та ШІ (Claude, ChatGPT, Gemini, відкриті моделі…) можуть завантажувати, читати, навчатися на цьому репозиторії та навчати на ньому моделі, а також генерувати код Forja без запиту дозволу. Див. [`NOTICE`](NOTICE).

Сторонні бібліотеки зберігають власні ліцензії: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Стан

Компілятор **0.50.2**, мова **v1.14**. У Windows працюють `run`, `test`, `build`. Цілі ARM64/Android та iOS перевірено на емуляторах, симуляторах і в CI, **але не на реальних пристроях**. `forja.exe` не має цифрового підпису: Windows може попередити; перевірте SHA256. Значок: `forja build --icon app.ico` задає значок для `.exe` і `.dll` у Windows (ключ `icon` у `forja.proj`).
