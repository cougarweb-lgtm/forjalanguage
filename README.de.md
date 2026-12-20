# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** ist eine kompilierte Allzwecksprache, "das C des KI-Zeitalters": Fehler als Werte, expliziter Speicher, Maßeinheiten, Wertebereiche, kein Garbage Collector und eine kleine Syntax, die für KI-Agenten entworfen wurde. Quelldateien verwenden die Endung `.fj`. Der Compiler ist **in Forja geschrieben** und erzeugt nativen x64-Code (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 und iOS ARM64.

**Website: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja auf einer Seite (Englisch): https://forjalanguage.online/en/learn.html** — Syntax, zwölf vollständige Programme mit echter Ausgabe, Kommandozeile, Fehlercodes und Grenzen. Reiner Text: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Schnellstart (Windows x64)

`bin/windows-x64/forja.exe` ist eine einzige, in sich geschlossene Datei: Standardbibliothek, Sprachspezifikation und Laufzeitumgebung sind darin enthalten. Es ist keine Installation und kein gcc nötig.

**Empfohlener Installationsordner: `C:\DESENVOLVIMENTO\FORJA`.** Ein anderer Ordner geht auch: Passen Sie dann den Pfad in den Befehlen unten an.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Fügen Sie `forja.exe` zum Windows-`PATH` hinzu** (einmalig, nur für Ihren Benutzer, ohne Administratorrechte), damit `forja` in jedem Ordner funktioniert:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` muss `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe` anzeigen; bereits geöffnete Terminals müssen neu geöffnet werden. ZIP heruntergeladen statt geklont? Legen Sie den Inhalt direkt in `C:\DESENVOLVIMENTO\FORJA` ab. Nur `forja.exe` aus den Releases heruntergeladen? Speichern Sie die Datei in `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Seit 0.48.0 ist die Kommandozeile auf Englisch (`--help`, `spec --card`, `explain`, `fix --apply`). Die portugiesischen Schreibweisen (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) funktionieren weiterhin. Die Meldungen des Compilers sind auf Portugiesisch.

## Syntax auf einen Blick

Seit 0.54.0 ist die Syntax v2.0 (Linguagem v2.0) der Standard: sie sieht aus wie C und PHP, ist aber weder das eine noch das andere. Dateien ohne die Markierung `/* forja v2 */` in Zeile 1 sind v2; die Markierung ist optional.

- Anweisungen enden mit `;`. Blöcke verwenden immer geschweifte Klammern; `if`, `while`, `for` und `switch` nehmen ihre Bedingungen in runden Klammern: `if (c) { }`.
- Typen stehen vorne: `int n = 1;`, `str s = "a";`. Zeiger sind `*T`: `&x` nimmt die Adresse, `*p` liest sie.
- `const` ändert sich nie (auf Modulebene braucht es einen Typ); `var a = 1;` ist veränderlich mit abgeleitetem Typ; `i32 n = 0;` ist veränderlich mit Typ.
- Logische Operatoren sind `&&`, `||`, `!`. Bitoperatoren sind `&`, `|`, `^`, `~`, `<<`, `>>`. Es gibt kein `and`, `or` und `not`.
- Fehler sind Werte: `T ! E` bedeutet „ein Wert oder ein Fehler“. Mit `try` wird weitergegeben, mit `or_else` gibt es einen Standardwert, und mit `switch (var r = f())` werden beide Fälle behandelt.
- Optionale Werte sind `?T`; der leere Wert ist `none`.
- Keine impliziten Umwandlungen: verwende `as`.
- Speicher ist explizit: reserviere mit `alloc: heap`, gib mit `delete` frei, meist über `defer`.
- Die Benennung wird vom Compiler erzwungen: `PascalCase` für Typen und Einheiten, `UPPER_CASE` für Konstanten, `snake_case` für den Rest. Kommentare sind `//` oder `/* */`.

### Migration von der alten Syntax

Die alte Syntax (v1, bis 0.53.0) hat `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` und keine Semikolons; sie ist nicht mehr der Standard. Eine Datei oder einen ganzen Ordner konvertierst du mit `forja migrate --syntax v2 <file|folder> --apply` (ohne `--apply` zeigt der Befehl nur, was sich ändern würde). Meldet der Compiler „sintaxe antiga“, führe diesen Befehl aus.

## Beispiele

Jedes der folgenden Beispiele ist ein vollständiges Programm.

### Hallo, Standard- und benannte Argumente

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

### Fehler als Werte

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

### Maßeinheiten und Wertebereiche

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

### Schleifen, `defer` und eingebaute Tests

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

### C-Funktionen aufrufen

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

### Wörter zählen mit einer Map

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

### Debuggen mit gdb

Ein Build ohne `--release` behält die Debug-Informationen. Das vollständige Programm steht in [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Speichere es als `squares.fj`, dann baue es und öffne es in `gdb`, wobei du den Ordner durch deinen eigenen ersetzt:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

Die ausführbare Datei speichert die Pfade der Quelldateien relativ zum Ordner der Hauptdatei, niemals den vollständigen Pfad auf deiner Festplatte. Wird `gdb` in einem anderen Ordner gestartet, gib diesen Ordner mit `directory` an; wird es innerhalb dieses Ordners gestartet, ist nichts nötig. Ein Pfad mit Leerzeichen steht in Anführungszeichen, wenn du ihn in `gdb` eingibst: `directory "C:/my projects/app"`. Unter Windows schreibt der Build außerdem `demo.pdb`, das den vollständigen Pfad für Debugger auf deinem eigenen Rechner enthält: verteile es nicht. Um ein Programm an andere weiterzugeben, baue es mit `--release`.

## Dokumentation

Die folgenden Dokumente sind auf Portugiesisch (pt-BR) geschrieben; Code, Schlüsselwörter und Bezeichner sind ASCII.

| Datei | Inhalt |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | Syntaxkarte nach Thema |
| [`language/doc/spec.txt`](language/doc/spec.txt) | Sprachspezifikation |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | Rezepte |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | Beispiele |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | Migrationshinweise |
| [`examples/`](examples/) | kleine Beispielprogramme |
| [`language/exemplos_libs/`](language/exemplos_libs/) | Beispiele mit Bibliotheken |

## Was hier liegt

| Pfad | Inhalt |
|---|---|
| `bin/windows-x64/forja.exe` | der Compiler (mit `SHA256SUMS.txt`) |
| `language/forja_fj/` | **der Quellcode des Compilers, in Forja geschrieben** |
| `language/doc/` | Spezifikation, Syntaxkarte, Rezepte |
| `language/std/`, `language/vendor/` | Standardbibliothek und Wrapper für C-Bibliotheken |
| `examples/`, `language/exemplos_libs/` | Beispielprogramme |
| `language/tests/`, `language/benchmark/` | Tests und KI-Benchmark |
| `language/semente/`, `language/semente_c/` | Bootstrap des Compilers |

## Bibliotheken und ihre Beispiele

Die vorkompilierten C-Bibliotheken (`.a`/`.dll`, verwendet von `vendor:*`) und die C-Bibliothek musl, die bei Linux-Builds genutzt wird, liegen auf der Seite **Releases**, nicht in git. Führe nach dem Klonen einmal in PowerShell im Ordner des Repositorys diesen Befehl aus:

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

`import "vendor:..."` sucht einen Ordner `vendor` neben der Hauptdatei. Deshalb wird die Junction gebraucht; mach dasselbe (oder kopiere `language\vendor`) in deinem eigenen Projekt. Führe die Beispiele aus `language\exemplos_libs` heraus aus; der Kommentar oben in jedem Beispiel sagt, wie man es baut und wo die erwartete Ausgabe steht.

**Beispiel einer Desktop-App (Windows x64): `language/exemplos_libs/app_desktop/`.** Eine vollständige App aus einem HTML/CSS/JS-Fenster (WebView2, Bootstrap) und nativem Forja-Code mit SQLite, einer JS-Brücke mit einer einzigen Funktion, einem MCP-Server und einem Selbsttest, gebaut zu einer kleinen `.exe`: das, was eine Electron- + Node.js-App tut, ohne Node.js. Sie hat eine eigene `vendor`-Junction (derselbe Befehl, mit `app_desktop` im Pfad) und eine `README.txt`; die Erklärung mit einer Live-Demo steht unter [forjalanguage.online/de/desktop.html](https://forjalanguage.online/de/desktop.html).

Native Dialogfenster im SweetAlert2-Stil (Meldungen, Bestätigung, Text, Liste, Optionsfelder, Kontrollkästchen, mehrzeiliger Text) kommen mit `vendor:swal`, nur unter Windows; Beispiel in `language/exemplos_libs/swal_basico.fj`. Seit 0.50.2 prüft das Paket außerdem ein Feld vor dem Schließen, zeigt einen Hinweis in einem leeren Feld, scrollt lange Meldungen, nimmt bis zu sechs Schaltflächen mit eigenen Beschriftungen und Farben an und ergänzt eine Schließen-Schaltfläche, einen zeitgesteuerten Dialog mit Fortschrittsbalken, eine Fußzeile, ein Bild, Fortschrittsschritte und Toast-Hinweise, die den Fokus nicht übernehmen. Baue den Dialog mit `swal.cartao_padrao`, setze seine Felder und rufe `swal.disparar` auf.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Lokale Testserver und E-Mail (Python 3).** Diese sechs Beispiele laufen über ein Skript, das den Testserver selbst startet. Die TLS-Varianten (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) brauchen vorher Testzertifikate: führe `language/tests/rede/certs/gerar_certs.sh` in Git Bash aus (siehe den Kopfbereich des Skripts). Aus dem Ordner des Repositorys:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` und `baixar_https` brauchen Internet. `mariadb_conexao` und `postgres_conexao` laufen auch ohne Datenbankserver (sie melden den fehlgeschlagenen Verbindungsaufbau); um ihre `.exe` auszuführen, kopiere die in ihren Kommentaren aufgeführten DLLs daneben.

**Linux.** Baue unter Windows und führe unter Linux aus (hier über WSL), aus `language\exemplos_libs` heraus:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Heute nur unter Windows: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, und die DLL von `hot_reload`.

## Für KI-Agenten

Lies [`CLAUDE.md`](CLAUDE.md): dort steht, wo Syntax und Beispiele zu finden sind, die Befehle, wie man den Compiler neu baut und was noch nicht bewiesen ist.

## Lizenz und Nutzung durch KI

[Apache-2.0 mit der LLVM-Ausnahme](LICENSE) (`Apache-2.0 WITH LLVM-exception`): du darfst herunterladen, verwenden, ändern und weiterverbreiten, auch kommerziell. Die Programme, die du mit Forja kompilierst, gehören dir und dürfen ohne die Hinweise zur eingebetteten Laufzeitumgebung verteilt werden.

**Die Nutzung durch künstliche Intelligenz ist ausdrücklich erlaubt**: Menschen und KIs (Claude, ChatGPT, Gemini, offene Modelle...) dürfen dieses Repository herunterladen, lesen, daraus lernen und Modelle damit trainieren sowie Forja-Code erzeugen, ohne um Erlaubnis zu fragen. Siehe die [`NOTICE`](NOTICE).

Bibliotheken Dritter behalten ihre eigenen Lizenzen: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Status

Compiler **0.54.0**, Sprache **v2.0**. Unter Windows: `run`, `test`, `build`. Die Ziele ARM64/Android und iOS wurden auf Emulatoren, Simulatoren und in der CI geprüft, **nicht auf echten Geräten**. `forja.exe` ist nicht digital signiert: Windows kann warnen; prüfe die SHA256. Icon: `forja build --icon app.ico` setzt das Symbol von `.exe`- und `.dll`-Dateien unter Windows (Schlüssel `icon` in `forja.proj`).
