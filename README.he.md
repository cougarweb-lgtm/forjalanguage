# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** היא שפת תכנות מקומפלת לשימוש כללי, "ה-C של עידן ה-AI": שגיאה היא ערך, זיכרון מפורש, יחידות מידה, טווחי ערכים, ללא GC ותחביר קטן שנועד לסוכני AI. קובצי המקור משתמשים בסיומת `.fj`. הקומפיילר **כתוב ב-Forja** ומייצר קוד x64 מקורי (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 ו-iOS ARM64.

**אתר: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja בעמוד אחד (באנגלית): https://forjalanguage.online/en/learn.html** — תחביר, שנים-עשר תוכניות שלמות עם פלט אמיתי, שורת פקודה, קודי שגיאה וגבולות. טקסט פשוט: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## התחלה מהירה (Windows x64)

`bin/windows-x64/forja.exe` הוא קובץ אחד עצמאי: הספרייה הסטנדרטית, מפרט השפה וה-runtime נמצאים בתוכו. אין צורך בהתקנה ואין צורך ב-gcc.

**תיקיית ההתקנה המומלצת: `C:\DESENVOLVIMENTO\FORJA`.** אפשר לבחור תיקייה אחרת, ואז יש להחליף את הנתיב בפקודות שלהלן.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**הוסיפו את `forja.exe` ל-`PATH` של Windows** (פעם אחת, למשתמש שלכם בלבד, ללא הרשאות מנהל), כדי שהפקודה `forja` תעבוד מכל תיקייה:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

הפקודה `where.exe forja` צריכה להציג את `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; מסופים שכבר היו פתוחים צריך לפתוח מחדש. הורדתם ZIP במקום לשכפל? שימו את תוכנו ישירות בתוך `C:\DESENVOLVIMENTO\FORJA`. הורדתם רק את `forja.exe` מ-Releases? שמרו אותו ב-`C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

מאז 0.48.0 שורת הפקודה היא באנגלית (`--help`, `spec --card`, `explain`, `fix --apply`). הצורות בפורטוגזית (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) ממשיכות לעבוד. הודעות הקומפיילר הן בפורטוגזית.

## תחביר במבט אחד

- הצהרה אחת בכל שורה, בלוקים תמיד עם סוגריים מסולסלים, בלי נקודה-פסיק ובלי סוגריים סביב התנאים של `if` / `while` / `for`.
- `let` הוא בלתי משתנה, `var` הוא משתנה, ו-`const` דורש טיפוס.
- אופרטורים לוגיים הם `and`, `or`, `not`. אין `&&`, `||` או `!`.
- שגיאות הן ערכים: `T ! E` פירושו "ערך או שגיאה". משתמשים ב-`try` כדי להעביר הלאה, ב-`or_else` לערך ברירת מחדל וב-`switch` לטיפול בשני המקרים.
- ערכים אופציונליים הם `?T`; הערך הריק הוא `none`.
- אין המרות מרומזות: משתמשים ב-`as`.
- הזיכרון מפורש: מקצים עם `alloc = heap`, משחררים עם `delete`, בדרך כלל דרך `defer`.
- הקומפיילר אוכף את השמות: `PascalCase` לטיפוסים וליחידות, `UPPER_CASE` לקבועים, `snake_case` לשאר. הערות הן רק `//`.

## דוגמאות

כל דוגמה למטה היא תוכנית שלמה.

### שלום, ארגומנטים ברירת מחדל ובשם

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

### שגיאות כערכים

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

### יחידות מידה וטווחי ערכים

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

### לולאות, `defer` ובדיקות מובנות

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

### קריאה לפונקציות C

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

### ספירת מילים עם מפה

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

### ניפוי באגים עם gdb

בנייה בלי `--release` שומרת על מידע הניפוי. התוכנית המלאה נמצאת ב-[`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

שמרו אותה כ-`squares.fj`, בנו אותה ופתחו אותה ב-`gdb`, והחליפו את התיקייה בתיקייה שלכם:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

הקובץ הפעיל שומר את הנתיבים של קובצי המקור ביחס לתיקייה של הקובץ הראשי, ולעולם לא את הנתיב המלא בדיסק שלכם. כש-`gdb` נפתח בתיקייה אחרת, הצביעו עליה עם `directory`; כשהוא נפתח בתוך התיקייה, אין צורך בשום דבר. נתיב עם רווחים נכתב בין מרכאות כשמקלידים אותו בתוך `gdb`: `directory "C:/my projects/app"`. ב-Windows הבנייה כותבת גם את `demo.pdb`, שמכיל את הנתיב המלא לצורך ניפוי באגים במחשב שלכם: אל תפיצו אותו. כדי למסור תוכנית לאדם אחר, בנו אותה עם `--release`.

## תיעוד

המסמכים שלהלן כתובים בפורטוגזית (pt-BR); קוד, מילות מפתח ומזהים הם ASCII.

| קובץ | תוכן |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | כרטיס התחביר לפי נושא |
| [`language/doc/spec.txt`](language/doc/spec.txt) | מפרט השפה |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | מתכונים |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | דוגמאות |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | הערות מעבר |
| [`examples/`](examples/) | תוכניות דוגמה קטנות |
| [`language/exemplos_libs/`](language/exemplos_libs/) | דוגמאות עם ספריות |

## מה יש כאן

| נתיב | תוכן |
|---|---|
| `bin/windows-x64/forja.exe` | הקומפיילר (עם `SHA256SUMS.txt`) |
| `language/forja_fj/` | **קוד המקור של הקומפיילר, כתוב ב-Forja** |
| `language/doc/` | מפרט, כרטיס תחביר, מתכונים |
| `language/std/`, `language/vendor/` | הספרייה הסטנדרטית ועטיפות לספריות C |
| `examples/`, `language/exemplos_libs/` | תוכניות דוגמה |
| `language/tests/`, `language/benchmark/` | בדיקות ובנצ'מרק AI |
| `language/semente/`, `language/semente_c/` | ה-bootstrap של הקומפיילר |

## ספריות והדוגמאות שלהן

הספריות C המוכנות מראש (`.a`/`.dll`, בשימוש `vendor:*`) וספריית ה-C musl שבה משתמשים ב-builds של Linux נמצאות בעמוד **Releases**, לא ב-git. אחרי השכפול, הריצו פעם אחת ב-PowerShell, בתיקיית המאגר:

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

`import "vendor:..."` מחפש תיקייה בשם `vendor` ליד הקובץ הראשי. לכן צריך את ה-junction; עשו את אותו דבר (או העתיקו את `language\vendor`) בפרויקט שלכם. הריצו את הדוגמאות מתוך `language\exemplos_libs`; ההערה בראש כל אחת מהן מסבירה איך לבנות אותה ואיפה נמצא הפלט הצפוי.

**דוגמה לאפליקציית שולחן עבודה (Windows x64): `language/exemplos_libs/app_desktop/`.** אפליקציה שלמה, שמורכבת מחלון HTML/CSS/JS (WebView2, Bootstrap) וקוד Forja מקורי עם SQLite, גשר JS בפונקציה אחת, שרת MCP ובדיקה עצמית, ונבנית ל-`.exe` קטן אחד: מה שאפליקציית Electron + Node.js עושה, בלי Node.js. יש לה junction `vendor` משלה (אותה פקודה, עם `app_desktop` בנתיב) ו-`README.txt`; ההסבר, עם הדגמה חיה, נמצא ב-[forjalanguage.online/he/desktop.html](https://forjalanguage.online/he/desktop.html).

תיבות דו-שיח מקוריות בסגנון SweetAlert2 (הודעות, אישור, טקסט, רשימה, כפתורי בחירה, תיבת סימון, טקסט רב-שורתי) מגיעות עם `vendor:swal`, רק ב-Windows; דוגמה ב-`language/exemplos_libs/swal_basico.fj`. החל מגרסה 0.50.2 החבילה בודקת גם שדה לפני הסגירה, מציגה רמז בתוך שדה ריק, גוללת הודעות ארוכות, מקבלת עד שישה כפתורים עם כיתובים וצבעים משלכם, ומוסיפה כפתור סגירה, תיבה מתוזמנת עם פס התקדמות, כותרת תחתונה, תמונה, שלבי התקדמות והודעות toast שאינן לוקחות את הפוקוס. בנו את התיבה עם `swal.cartao_padrao`, הגדירו את השדות שלה והפעילו את `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**שרתי בדיקה מקומיים ודואר אלקטרוני (Python 3).** שש הדוגמאות האלה רצות דרך סקריפט שמעלה את שרת הבדיקה בעצמו. אלה שמשתמשים ב-TLS (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) צריכים קודם תעודות בדיקה: הריצו את `language/tests/rede/certs/gerar_certs.sh` ב-Git Bash (ראו את הכותרת שלו). מתיקיית המאגר:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` ו-`baixar_https` דורשים אינטרנט. `mariadb_conexao` ו-`postgres_conexao` רצים גם בלי שרת מסד נתונים (הם מדווחים על כשל החיבור); כדי להריץ את ה-`.exe` שלהם, העתיקו לידם את ה-DLL שמופיעים בהערות שלהם.

**Linux.** בנו ב-Windows והריצו ב-Linux (כאן דרך WSL), מתוך `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

רק ב-Windows כרגע: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, וה-DLL של `hot_reload`.

## לסוכני AI

קראו את [`CLAUDE.md`](CLAUDE.md): הוא מסביר איפה נמצאים התחביר והדוגמאות, הפקודות, איך לבנות מחדש את הקומפיילר, ומה עדיין לא הוכח.

## רישיון ושימוש ב-AI

[Apache-2.0 עם חריגת LLVM](LICENSE) (`Apache-2.0 WITH LLVM-exception`): מותר להוריד, להשתמש, לשנות ולהפיץ מחדש, כולל לשימוש מסחרי. התוכניות שאתם מקמפלים עם Forja שייכות לכם, וניתן להפיץ אותן בלי ההודעות של ה-runtime המוטמע.

**שימוש בבינה מלאכותית מותר במפורש**: אנשים ו-AI (Claude, ChatGPT, Gemini, מודלים פתוחים...) רשאים להוריד, לקרוא וללמוד מהמאגר הזה, לאמן עליו מודלים וליצור קוד Forja, בלי לבקש רשות. ראו את [`NOTICE`](NOTICE).

ספריות של צד שלישי שומרות על הרישיונות שלהן: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## מצב

קומפיילר **0.50.2**, שפה **v1.14**. ב-Windows: `run`, `test`, `build`. היעדים ARM64/Android ו-iOS הוכחו באמולטורים, בסימולטורים וב-CI, **לא על מכשירים אמיתיים**. `forja.exe` אינו חתום דיגיטלית: Windows עשוי להציג אזהרה; בדקו את ה-SHA256. סמל: `forja build --icon app.ico` קובע את הסמל של קובצי `.exe` ו-`.dll` ב-Windows (המפתח `icon` ב-`forja.proj`).
