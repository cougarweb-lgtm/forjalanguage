# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** er et kompilert programmeringsspråk for allmenn bruk, «C for KI-alderen»: feil som verdier, eksplisitt minne, måleenheter, verdiområder, ingen søppelinnsamler (GC) og en liten syntaks laget for KI-agenter. Kildefiler bruker filendelsen `.fj`. Kompilatoren er **skrevet i Forja** og lager native x64-kode (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 og iOS ARM64.

**Nettsted: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja på én side (på engelsk): https://forjalanguage.online/en/learn.html** — syntaks, tolv komplette programmer med ekte utdata, kommandolinje, feilkoder og begrensninger. Ren tekst: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Hurtigstart (Windows x64)

`bin/windows-x64/forja.exe` er én selvstendig fil: standardbiblioteket, språkspesifikasjonen og runtime ligger inni. Ingen installasjon og ingen gcc trengs.

**Foreslått installasjonsmappe: `C:\DESENVOLVIMENTO\FORJA`.** En annen mappe går også fint: endre da stien i kommandoene nedenfor.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Legg `forja.exe` til i Windows `PATH`** (én gang, bare for din bruker, uten administrator), slik at `forja` virker i alle mapper:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` skal vise `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; terminaler som allerede var åpne, må åpnes på nytt. Lastet du ned ZIP-filen i stedet for å klone? Legg innholdet direkte i `C:\DESENVOLVIMENTO\FORJA`. Lastet du bare ned `forja.exe` fra Releases? Lagre den i `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Siden 0.48.0 er kommandolinjen på engelsk (`--help`, `spec --card`, `explain`, `fix --apply`). De portugisiske formene (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) fungerer fortsatt. Kompilatorens meldinger er på portugisisk.

## Syntaks i korthet

Fra 0.54.0 er syntaksen v2.0 (Linguagem v2.0), standarden: den ligner C og PHP, men er verken det ene eller det andre. Filer uten markeringen `/* forja v2 */` på linje 1 er v2; markeringen er valgfri.

- Setninger avsluttes med `;`. Blokker bruker alltid klammeparenteser; `if`, `while`, `for` og `switch` har betingelsene sine i parentes: `if (c) { }`.
- Typer står først: `int n = 1;`, `str s = "a";`. Pekere er `*T`: `&x` tar adressen og `*p` leser den.
- `const` endrer seg aldri (på toppnivå kreves en type); `var a = 1;` er foranderlig med utledet type; `i32 n = 0;` er foranderlig med type.
- Logiske operatorer er `&&`, `||`, `!`. Bitoperatorer er `&`, `|`, `^`, `~`, `<<`, `>>`. Det finnes ingen `and`, `or` eller `not`.
- Feil er verdier: `T ! E` betyr «en verdi eller en feil». Bruk `try` til å videresende, `or_else` til en standardverdi og `switch (var r = f())` til å håndtere begge deler.
- Valgfrie verdier er `?T`; den tomme verdien er `none`.
- Ingen implisitte konverteringer: bruk `as`.
- Minnet er eksplisitt: alloker med `alloc: heap`, frigjør med `delete`, vanligvis gjennom `defer`.
- Navngivning håndheves av kompilatoren: `PascalCase` for typer og enheter, `UPPER_CASE` for konstanter og `snake_case` for resten. Kommentarer er `//` eller `/* */`.

### Migrering fra den gamle syntaksen

Den gamle syntaksen (v1, brukt t.o.m. 0.53.0) har `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` og ingen semikolon; den er ikke lenger standard. Konverter en fil eller en hel mappe med `forja migrate --syntax v2 <file|folder> --apply` (uten `--apply` vises bare hva som ville endret seg). Hvis kompilatoren melder «sintaxe antiga», kjør denne kommandoen.

## Eksempler

Hvert eksempel nedenfor er et komplett program.

### Hei, standardverdier og navngitte argumenter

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

### Feil som verdier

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

### Måleenheter og verdiområder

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

### Løkker, `defer` og innebygde tester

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

### Kalle C-funksjoner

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

### Telle ord med et kart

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

### Feilsøking med gdb

Et bygg uten `--release` beholder feilsøkingsinformasjon. Hele programmet finnes i [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Lagre den som `squares.fj`, bygg den og åpne den i `gdb`, og bytt ut mappen med din egen:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

Den kjørbare filen lagrer kildestier i forhold til mappen til hovedfilen, aldri hele stien på disken din. Når `gdb` startes i en annen mappe, peker du ut prosjektmappen med `directory`; startet inne i mappen trengs ingenting. En sti med mellomrom står i anførselstegn når du skriver i `gdb`: `directory "C:/my projects/app"`. På Windows skriver bygget også `demo.pdb`, som beholder hele stien for feilsøking på din egen maskin: ikke distribuer den. Om du vil gi et program til noen andre, bygg det med `--release`.

## Dokumentasjon

Dokumentene nedenfor er skrevet på portugisisk (pt-BR); kode, nøkkelord og identifikatorer er ASCII.

| Fil | Innhold |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | syntakskort, etter emne |
| [`language/doc/spec.txt`](language/doc/spec.txt) | språkspesifikasjon |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | oppskrifter |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | eksempler |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | migreringsnotater |
| [`examples/`](examples/) | små eksempelprogrammer |
| [`language/exemplos_libs/`](language/exemplos_libs/) | eksempler med biblioteker |

## Hva som finnes her

| Sti | Innhold |
|---|---|
| `bin/windows-x64/forja.exe` | kompilatoren (med `SHA256SUMS.txt`) |
| `language/forja_fj/` | **kompilatorens kildekode, skrevet i Forja** |
| `language/doc/` | spesifikasjon, syntakskort, oppskrifter |
| `language/std/`, `language/vendor/` | standardbibliotek og omslag for C-biblioteker |
| `examples/`, `language/exemplos_libs/` | eksempelprogrammer |
| `language/tests/`, `language/benchmark/` | tester og KI-benchmark |
| `language/semente/`, `language/semente_c/` | bootstrap for kompilatoren |

## Biblioteker og deres eksempler

De forhåndskompilerte C-bibliotekene (`.a`/`.dll`, brukt av `vendor:*`) og C-biblioteket musl som brukes ved bygg for Linux ligger under **Releases**-siden, ikke i git. Etter kloning kjører du dette én gang i PowerShell, i repositoriemappen:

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

`import "vendor:..."` leter etter en mappe `vendor` ved siden av hovedfilen. Derfor trengs junctionen; gjør det samme (eller kopier `language\vendor`) i ditt eget prosjekt. Kjør eksemplene inne i `language\exemplos_libs`; kommentaren øverst i hvert eksempel forteller hvordan det bygges og hvor den forventede utdataen ligger.

**Eksempel på skrivebordsapp (Windows x64): `language/exemplos_libs/app_desktop/`.** En komplett app bygget av et HTML/CSS/JS-vindu (WebView2, Bootstrap) og native Forja-kode med SQLite, en JS-bro med én funksjon, en MCP-server og en selvtest, bygget til én liten `.exe`: det en Electron- + Node.js-app gjør, uten Node.js. Den har en egen `vendor`-junction (samme kommando, med `app_desktop` i stien) og en `README.txt`; forklaringen, med en live demo, ligger på [forjalanguage.online/no/desktop.html](https://forjalanguage.online/no/desktop.html).

Native dialogbokser i SweetAlert2-stil (meldinger, bekreftelse, tekst, liste, alternativknapper, avkrysningsboks, flerlinjet tekst) følger med `vendor:swal`, bare Windows; eksempel i `language/exemplos_libs/swal_basico.fj`. Fra 0.50.2 sjekker pakken også et felt før den lukkes, viser et hint i et tomt felt, ruller lange meldinger, tar imot opptil seks knapper med egne tekster og farger, og legger til en lukkeknapp, en tidsstyrt boks med fremdriftsindikator, en bunntekst, et bilde, fremdriftstrinn og toast-varsler som ikke tar fokus. Bygg boksen med `swal.cartao_padrao`, sett feltene og kall `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Lokale testservere og e-post (Python 3).** `http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local` og `mail_mime` kjøres via et skript som starter testserveren for deg. De som bruker TLS (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) trenger først testsertifikater: kjør `language/tests/rede/certs/gerar_certs.sh` i Git Bash (se toppen av den). Fra repositoriemappen:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` og `baixar_https` krever internett. `mariadb_conexao` og `postgres_conexao` kjører også uten databaseserver (de rapporterer den mislykkede tilkoblingen); for å kjøre deres `.exe` kopierer du DLL-ene som er listet i kommentarene ved siden av den.

**Linux.** Kompiler på Windows og kjør på Linux (her via WSL), inne i `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Kun Windows så langt: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https` og DLL-en til `hot_reload`.

## For KI-agenter

Les [`CLAUDE.md`](CLAUDE.md): den forteller hvor syntaksen og eksemplene finnes, kommandoene, hvordan kompilatoren bygges på nytt, og hva som ennå ikke er bevist.

## Lisens og KI-bruk

[Apache-2.0 med LLVM-unntaket](LICENSE) (`Apache-2.0 WITH LLVM-exception`): du kan laste ned, bruke, endre og videredistribuere, også kommersielt. Programmer du kompilerer med Forja er dine og kan distribueres uten merknadene for den innebygde runtimen.

**Bruk av kunstig intelligens er uttrykkelig tillatt**: mennesker og KI-er (Claude, ChatGPT, Gemini, åpne modeller…) kan laste ned, lese, lære av og trene modeller på dette repositoriet, og generere Forja-kode, uten å spørre om lov. Se [`NOTICE`](NOTICE).

Tredjepartsbiblioteker beholder sine egne lisenser: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Status

Kompilatoren **0.54.0**, språket **v2.0**. På Windows: `run`, `test`, `build`. Målene ARM64/Android og iOS er verifisert i emulatorer, simulatorer og CI, **ikke på ekte enheter**. `forja.exe` er ikke digitalt signert: Windows kan advare; sjekk SHA256. Ikon: `forja build --icon app.ico` setter ikonet for `.exe`- og `.dll`-filer på Windows (nøkkelen `icon` i `forja.proj`).
