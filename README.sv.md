# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** är ett kompilerat programspråk för allmänt bruk, "C för AI-eran": fel som värden, explicit minne, måttenheter, värdeintervall, ingen skräpinsamlare (GC) och en liten syntax utformad för AI-agenter. Källfiler använder filändelsen `.fj`. Kompilatorn är **skriven i Forja** och genererar native x64-kod (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 och iOS ARM64.

**Webbplats: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja på en sida (på engelska): https://forjalanguage.online/en/learn.html** — syntax, tolv kompletta program med verklig utdata, kommandorad, felkoder och begränsningar. Ren text: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Snabbstart (Windows x64)

`bin/windows-x64/forja.exe` är en enda självständig fil: standardbiblioteket, språkspecifikationen och runtime ingår. Ingen installerare och ingen gcc behövs.

**Föreslagen installationsmapp: `C:\DESENVOLVIMENTO\FORJA`.** En annan mapp går också bra: ändra då sökvägen i kommandona nedan.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Lägg till `forja.exe` i Windows `PATH`** (en gång, bara för din användare, utan administratör), så att `forja` fungerar i alla mappar:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` ska visa `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; terminaler som redan var öppna måste öppnas på nytt. Laddade du ned ZIP-filen i stället för att klona? Lägg innehållet direkt i `C:\DESENVOLVIMENTO\FORJA`. Laddade du bara ned `forja.exe` från Releases? Spara den i `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Sedan 0.48.0 är kommandoraden på engelska (`--help`, `spec --card`, `explain`, `fix --apply`). De portugisiska formerna (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) fungerar fortfarande. Kompilatorns meddelanden är på portugisiska.

## Syntax i korthet

- En sats per rad, block använder alltid klammerparenteser, inga semikolon och inga parenteser runt villkoren i `if` / `while` / `for`.
- `let` är oföränderlig, `var` är föränderlig och `const` kräver en typ.
- Logiska operatorer är `and`, `or` och `not`. Det finns ingen `&&`, `||` eller `!`.
- Fel är värden: `T ! E` betyder "ett värde eller ett fel". Använd `try` för att vidarebefordra, `or_else` för ett standardvärde och `switch` för att hantera båda fallen.
- Valfria värden är `?T`; det tomma värdet är `none`.
- Inga implicita konverteringar: använd `as`.
- Minnet är explicit: allokera med `alloc = heap`, frigör med `delete`, oftast genom `defer`.
- Namngivningen tvingas fram av kompilatorn: `PascalCase` för typer och enheter, `UPPER_CASE` för konstanter och `snake_case` för resten. Kommentarer är bara `//`.

## Exempel

Varje exempel nedan är ett komplett program.

### Hej, standardvärden och namngivna argument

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

### Fel som värden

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

### Måttenheter och värdeintervall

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

### Loopar, `defer` och inbyggda tester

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

### Anropa C-funktioner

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

### Räkna ord med en karta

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

### Felsökning med gdb

Ett bygge utan `--release` behåller felsökningsinformation. Hela programmet finns i [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Spara den som `squares.fj`, bygg den och öppna den i `gdb`, och byt ut mappen mot din egen:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

Den körbara filen sparar källsökvägar i förhållande till mappen för huvudfilen, aldrig hela sökvägen på din disk. När `gdb` startas i en annan mapp pekar du ut projektmappen med `directory`; startad inne i mappen behövs inget. En sökväg med mellanslag skrivs inom citattecken när du skriver i `gdb`: `directory "C:/my projects/app"`. På Windows skriver bygget också `demo.pdb`, som behåller den fullständiga sökvägen för felsökning på din egen maskin: distribuera den inte. Om du vill ge ett program till någon annan, bygg det med `--release`.

## Dokumentation

Dokumenten nedan är skrivna på portugisiska (pt-BR); kod, nyckelord och identifierare är ASCII.

| Fil | Innehåll |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | syntaxkort, per ämne |
| [`language/doc/spec.txt`](language/doc/spec.txt) | språkspecifikation |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | recept |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | exempel |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | migreringsanteckningar |
| [`examples/`](examples/) | små exempelprogram |
| [`language/exemplos_libs/`](language/exemplos_libs/) | exempel med bibliotek |

## Vad som finns här

| Sökväg | Innehåll |
|---|---|
| `bin/windows-x64/forja.exe` | kompilatorn (med `SHA256SUMS.txt`) |
| `language/forja_fj/` | **kompilatorns källkod, skriven i Forja** |
| `language/doc/` | specifikation, syntaxkort, recept |
| `language/std/`, `language/vendor/` | standardbibliotek och omslag för C-bibliotek |
| `examples/`, `language/exemplos_libs/` | exempelprogram |
| `language/tests/`, `language/benchmark/` | tester och AI-benchmark |
| `language/semente/`, `language/semente_c/` | bootstrap för kompilatorn |

## Bibliotek och deras exempel

De förkompilerade C-biblioteken (`.a`/`.dll`, används av `vendor:*`) och C-biblioteket musl som används vid byggen för Linux finns på sidan **Releases**, inte i git. Efter att du klonat repositoriet kör du detta en gång i PowerShell, i repositoriets mapp:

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

`import "vendor:..."` letar efter en mapp `vendor` bredvid huvudfilen. Därför behövs junctionen; gör detsamma (eller kopiera `language\vendor`) i ditt eget projekt. Kör exemplen inifrån `language\exemplos_libs`; kommentaren överst i varje exempel säger hur det byggs och var den förväntade utdatan finns.

**Exempel på skrivbordsapp (Windows x64): `language/exemplos_libs/app_desktop/`.** En komplett app, uppbyggd av ett HTML/CSS/JS-fönster (WebView2, Bootstrap) och native Forja-kod med SQLite, en JS-brygga med en enda funktion, en MCP-server och ett självtest, byggd till en liten `.exe`: det en Electron- + Node.js-app gör, utan Node.js. Den har en egen `vendor`-junction (samma kommando, med `app_desktop` i sökvägen) och en `README.txt`; förklaringen, med en live-demo, finns på [forjalanguage.online/sv/desktop.html](https://forjalanguage.online/sv/desktop.html).

Inbyggda dialogrutor i SweetAlert2-stil (meddelanden, bekräftelse, text, lista, alternativknappar, kryssruta, flerradig text) medföljer `vendor:swal`, endast Windows; exempel i `language/exemplos_libs/swal_basico.fj`. Från 0.50.2 kontrollerar paketet också ett fält innan det stängs, visar en ledtråd i ett tomt fält, rullar långa meddelanden, tar emot upp till sex knappar med egna etiketter och färger och lägger till en stängknapp, en tidsstyrd ruta med framstegsindikator, en sidfot, en bild, framstegssteg och toast-aviseringar som inte tar fokus. Bygg rutan med `swal.cartao_padrao`, ställ in dess fält och anropa `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Lokala testservrar och e-post (Python 3).** `http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local` och `mail_mime` körs via ett skript som startar testservern åt dig. De som använder TLS (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) behöver först testcertifikat: kör `language/tests/rede/certs/gerar_certs.sh` i Git Bash (se dess huvud). Från repositoriets mapp:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` och `baixar_https` kräver internet. `mariadb_conexao` och `postgres_conexao` körs också utan databasserver (de rapporterar det misslyckade anslutningsförsöket); för att köra deras `.exe` kopierar du bredvid den DLL-filerna som listas i kommentarerna.

**Linux.** Kompilera på Windows och kör på Linux (här via WSL), inifrån `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Endast Windows för tillfället: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https` och DLL-filen för `hot_reload`.

## För AI-agenter

Läs [`CLAUDE.md`](CLAUDE.md): där står var syntaxen och exemplen finns, kommandona, hur kompilatorn byggs om och vad som ännu inte har bevisats.

## Licens och AI-användning

[Apache-2.0 med LLVM-undantaget](LICENSE) (`Apache-2.0 WITH LLVM-exception`): du får ladda ner, använda, ändra och vidaredistribuera, även kommersiellt. Program som du kompilerar med Forja är dina och kan distribueras utan noticeringarna för den inbyggda runtimen.

**Användning av artificiell intelligens är uttryckligen tillåten**: personer och AI:er (Claude, ChatGPT, Gemini, öppna modeller…) får ladda ner, läsa, lära sig av och träna modeller på detta repositorium, och generera Forja-kod, utan att be om tillstånd. Se [`NOTICE`](NOTICE).

Tredjepartsbibliotek behåller sina egna licenser: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Status

Kompilatorn **0.50.2**, språket **v1.14**. På Windows: `run`, `test`, `build`. Målen ARM64/Android och iOS har verifierats i emulatorer, simulatorer och CI, **men inte på riktiga enheter**. `forja.exe` är inte digitalt signerad: Windows kan varna; kontrollera SHA256. Ikon: `forja build --icon app.ico` sätter ikonen för `.exe`- och `.dll`-filer på Windows (nyckeln `icon` i `forja.proj`).
