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

החל מ-0.54.0 התחביר הוא v2.0 (Linguagem v2.0), וזו ברירת המחדל: הוא דומה ל-C ול-PHP, אבל אינו אף אחד מהם. קבצים בלי הסימון `/* forja v2 */` בשורה 1 הם v2; הסימון אופציונלי.

- הצהרות מסתיימות ב-`;`. בלוקים תמיד עם סוגריים מסולסלים, ותנאים של `if`, `while`, `for` ו-`switch` מופיעים בסוגריים: `if (c) { }`.
- הטיפוסים באים קודם: `int n = 1;`, `str s = "a";`. מצביעים הם `*T`: `&x` לוקח את הכתובת ו-`*p` קורא אותה.
- `const` לעולם לא משתנה (ברמה העליונה נדרש טיפוס); `var a = 1;` הוא משתנה עם טיפוס מוסק; `i32 n = 0;` הוא משתנה עם טיפוס.
- אופרטורים לוגיים הם `&&`, `||`, `!`. אופרטורי ביטים הם `&`, `|`, `^`, `~`, `<<`, `>>`. אין `and`, `or` ו-`not`.
- שגיאות הן ערכים: `T ! E` פירושו "ערך או שגיאה". משתמשים ב-`try` כדי להעביר הלאה, ב-`or_else` לערך ברירת מחדל וב-`switch (var r = f())` לטיפול בשני המקרים.
- ערכים אופציונליים הם `?T`; הערך הריק הוא `none`.
- אין המרות מרומזות: משתמשים ב-`as`.
- הזיכרון מפורש: מקצים עם `alloc: heap`, משחררים עם `delete`, בדרך כלל דרך `defer`.
- הקומפיילר אוכף את השמות: `PascalCase` לטיפוסים וליחידות, `UPPER_CASE` לקבועים, `snake_case` לשאר. הערות הן `//` או `/* */`.

### מעבר מהתחביר הישן

התחביר הישן (v1, בשימוש עד 0.53.0) כולל `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` ובלי נקודה-פסיק; הוא כבר לא ברירת המחדל. המירו קובץ או תיקייה שלמה עם `forja migrate --syntax v2 <file|folder> --apply` (בלי `--apply` הפקודה רק מציגה מה היה משתנה). אם הקומפיילר מדווח "sintaxe antiga", הריצו את הפקודה הזו.

## דוגמאות

כל דוגמה למטה היא תוכנית שלמה.

### שלום, ארגומנטים ברירת מחדל ובשם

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

### שגיאות כערכים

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

### יחידות מידה וטווחי ערכים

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

### לולאות, `defer` ובדיקות מובנות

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

### קריאה לפונקציות C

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

### ספירת מילים עם מפה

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

### ניפוי באגים עם gdb

בנייה בלי `--release` שומרת על מידע הניפוי. התוכנית המלאה נמצאת ב-[`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

קומפיילר **0.54.0**, שפה **v2.0**. ב-Windows: `run`, `test`, `build`. היעדים ARM64/Android ו-iOS הוכחו באמולטורים, בסימולטורים וב-CI, **לא על מכשירים אמיתיים**. `forja.exe` אינו חתום דיגיטלית: Windows עשוי להציג אזהרה; בדקו את ה-SHA256. סמל: `forja build --icon app.ico` קובע את הסמל של קובצי `.exe` ו-`.dll` ב-Windows (המפתח `icon` ב-`forja.proj`).
