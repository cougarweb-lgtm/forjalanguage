# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** is een gecompileerde programmeertaal voor algemeen gebruik, "het C van het AI-tijdperk": fouten als waarde, expliciet geheugen, meeteenheden, waardebereiken, geen garbage collector en een kleine syntaxis die is ontworpen voor AI-agenten. Bronbestanden gebruiken de extensie `.fj`. De compiler is **geschreven in Forja** en genereert native x64-code (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 en iOS ARM64.

**Website: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja op één pagina (Engels): https://forjalanguage.online/en/learn.html** — syntaxis, twaalf complete programma's met echte uitvoer, opdrachtregel, foutcodes en limieten. Platte tekst: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Snelstart (Windows x64)

`bin/windows-x64/forja.exe` is een enkel, op zichzelf staand bestand: de standaardbibliotheek, de taalspecificatie en de runtime zitten erin. Je hoeft niets te installeren en gcc is niet nodig.

**Aanbevolen installatiemap: `C:\DESENVOLVIMENTO\FORJA`.** Een andere map kan ook: pas dan het pad in de onderstaande opdrachten aan.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Voeg `forja.exe` toe aan het Windows-`PATH`** (eenmalig, alleen voor je eigen gebruiker, zonder beheerdersrechten), zodat `forja` in elke map werkt:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` moet `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe` tonen; terminals die al open waren, moet je opnieuw openen. De ZIP gedownload in plaats van gekloond? Zet de inhoud rechtstreeks in `C:\DESENVOLVIMENTO\FORJA`. Alleen `forja.exe` uit Releases gedownload? Sla het op in `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Sinds 0.48.0 is de opdrachtregel in het Engels (`--help`, `spec --card`, `explain`, `fix --apply`). De Portugese vormen (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) werken nog steeds. De meldingen van de compiler zijn in het Portugees.

## Syntaxis in een oogopslag

Sinds 0.54.0 is de syntaxis v2.0 (Linguagem v2.0), de standaard: ze lijkt op C en PHP, maar is geen van beide. Bestanden zonder de markering `/* forja v2 */` op regel 1 zijn v2; de markering is optioneel.

- Statements eindigen met `;`. Blokken gebruiken altijd accolades; `if`, `while`, `for` en `switch` hebben hun condities tussen haakjes: `if (c) { }`.
- Typen staan vooraan: `int n = 1;`, `str s = "a";`. Pointers zijn `*T`: `&x` neemt het adres en `*p` leest het.
- `const` verandert nooit (op topniveau is een type verplicht); `var a = 1;` is veranderlijk met afgeleid type; `i32 n = 0;` is veranderlijk met type.
- Logische operatoren zijn `&&`, `||`, `!`. Bitoperatoren zijn `&`, `|`, `^`, `~`, `<<`, `>>`. Er bestaan geen `and`, `or` of `not`.
- Fouten zijn waarden: `T ! E` betekent "een waarde of een fout". Gebruik `try` om door te geven, `or_else` voor een standaardwaarde en `switch (var r = f())` om beide gevallen af te handelen.
- Optionele waarden zijn `?T`; de lege waarde is `none`.
- Geen impliciete conversies: gebruik `as`.
- Geheugen is expliciet: alloceer met `alloc: heap`, geef vrij met `delete`, meestal via `defer`.
- De compiler dwingt de naamgeving af: `PascalCase` voor typen en eenheden, `UPPER_CASE` voor constanten, `snake_case` voor de rest. Commentaar is `//` of `/* */`.

### Migratie van de oude syntaxis

De oude syntaxis (v1, gebruikt tot en met 0.53.0) kent `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` en geen puntkomma's; ze is niet langer de standaard. Converteer een bestand of een hele map met `forja migrate --syntax v2 <file|folder> --apply` (zonder `--apply` toont het alleen wat er zou veranderen). Meldt de compiler "sintaxe antiga", voer dan dit commando uit.

## Voorbeelden

Elk onderstaand voorbeeld is een volledig programma.

### Hallo, standaard- en benoemde argumenten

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

### Fouten als waarde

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

### Eenheden van meting en waardebereiken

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

### Lussen, `defer` en ingebouwde tests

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

### C-functies aanroepen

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

### Woorden tellen met een map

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

### Debuggen met gdb

Een build zonder `--release` behoudt de debuginformatie. Het volledige programma staat in [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Sla het op als `squares.fj`, bouw het en open het in `gdb`, en vervang de map door die van jou:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

Het uitvoerbare bestand bewaart de paden van de bronbestanden ten opzichte van de map van het hoofdbestand, nooit het volledige pad op je schijf. Als `gdb` in een andere map wordt geopend, wijs die map aan met `directory`; geopend binnen die map heeft het niets nodig. Een pad met spaties staat tussen aanhalingstekens wanneer je het in `gdb` typt: `directory "C:/my projects/app"`. Op Windows schrijft de build ook `demo.pdb`, dat het volledige pad bewaart voor debuggers op je eigen computer: deel dat niet. Om een programma aan anderen te geven, compileer je het met `--release`.

## Documentatie

De onderstaande documenten zijn in het Portugees (pt-BR) geschreven; code, trefwoorden en identifiers zijn ASCII.

| Bestand | Inhoud |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | syntaxiskaart per onderwerp |
| [`language/doc/spec.txt`](language/doc/spec.txt) | taalspecificatie |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | recepten |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | voorbeelden |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | migratienotities |
| [`examples/`](examples/) | kleine voorbeeldprogramma's |
| [`language/exemplos_libs/`](language/exemplos_libs/) | voorbeelden met bibliotheken |

## Wat er is

| Pad | Inhoud |
|---|---|
| `bin/windows-x64/forja.exe` | de compiler (met `SHA256SUMS.txt`) |
| `language/forja_fj/` | **de broncode van de compiler, geschreven in Forja** |
| `language/doc/` | specificatie, syntaxiskaart, recepten |
| `language/std/`, `language/vendor/` | standaardbibliotheek en wrappers voor C-bibliotheken |
| `examples/`, `language/exemplos_libs/` | voorbeeldprogramma's |
| `language/tests/`, `language/benchmark/` | tests en AI-benchmark |
| `language/semente/`, `language/semente_c/` | bootstrap van de compiler |

## Bibliotheken en hun voorbeelden

De vooraf gebouwde C-bibliotheken (`.a`/`.dll`, gebruikt door `vendor:*`) en de C-bibliotheek musl die bij Linux-builds wordt gebruikt, staan op de pagina **Releases**, niet in git. Voer na het klonen dit één keer uit in PowerShell, in de map van de repository:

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

`import "vendor:..."` zoekt een map `vendor` naast het hoofdbestand. Daarom is de junction nodig; doe hetzelfde (of kopieer `language\vendor`) in je eigen project. Voer de voorbeelden uit vanuit `language\exemplos_libs`; het commentaar bovenaan elk voorbeeld zegt hoe je het bouwt en waar de verwachte uitvoer staat.

**Voorbeeld desktop-app (Windows x64): `language/exemplos_libs/app_desktop/`.** Een volledige app, bestaande uit een HTML/CSS/JS-venster (WebView2, Bootstrap) en native Forja-code met SQLite, een JS-brug met één functie, een MCP-server en een zelftest, gebouwd tot één klein `.exe`-bestand: wat een Electron- + Node.js-app doet, zonder Node.js. Het heeft een eigen `vendor`-junction (hetzelfde commando, met `app_desktop` in het pad) en een `README.txt`; de uitleg, met een live demo, staat op [forjalanguage.online/nl/desktop.html](https://forjalanguage.online/nl/desktop.html).

Native dialoogvensters in de stijl van SweetAlert2 (berichten, bevestiging, tekst, lijst, keuzerondjes, selectievakje, meerregelige tekst) komen mee met `vendor:swal`, alleen Windows; voorbeeld in `language/exemplos_libs/swal_basico.fj`. Vanaf 0.50.2 controleert het pakket ook een veld voordat het sluit, toont een hint in een leeg veld, scrolt lange berichten, neemt tot zes knoppen met eigen labels en kleuren aan en voegt een sluitknop, een getimed venster met voortgangsbalk, een voettekst, een afbeelding, voortgangsstappen en toastmeldingen toe die de focus niet overnemen. Bouw het venster met `swal.cartao_padrao`, stel de velden in en roep `swal.disparar` aan.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Lokale testservers en e-mail (Python 3).** Deze zes voorbeelden draaien via een script dat de testserver zelf opstart. De TLS-varianten (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) hebben eerst testcertificaten nodig: voer `language/tests/rede/certs/gerar_certs.sh` uit in Git Bash (zie de kop van het script). Vanuit de map van de repository:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` en `baixar_https` hebben internet nodig. `mariadb_conexao` en `postgres_conexao` draaien ook zonder databaseserver (ze melden de mislukte verbinding); om hun `.exe` te draaien, kopieer je de DLL's uit de commentaren ernaast.

**Linux.** Bouw op Windows en draai op Linux (hier via WSL), vanuit `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Alleen op Windows voor nu: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, en de DLL van `hot_reload`.

## Voor AI-agenten

Lees [`CLAUDE.md`](CLAUDE.md): daar staat waar de syntaxis en de voorbeelden te vinden zijn, de opdrachten, hoe je de compiler opnieuw bouwt en wat nog niet bewezen is.

## Licentie en gebruik door AI

[Apache-2.0 met de LLVM-uitzondering](LICENSE) (`Apache-2.0 WITH LLVM-exception`): je mag downloaden, gebruiken, aanpassen en opnieuw verspreiden, ook commercieel. Programma's die je met Forja compileert zijn van jou en mogen worden verspreid zonder de kennisgevingen van de ingebedde runtime.

**Gebruik door kunstmatige intelligentie is uitdrukkelijk toegestaan**: mensen en AI's (Claude, ChatGPT, Gemini, open modellen...) mogen deze repository downloaden, lezen, ervan leren en er modellen mee trainen, en Forja-code genereren, zonder toestemming te vragen. Zie de [`NOTICE`](NOTICE).

Bibliotheken van derden behouden hun eigen licenties: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Status

Compiler **0.54.0**, taal **v2.0**. Op Windows: `run`, `test`, `build`. De doelen ARM64/Android en iOS zijn bewezen op emulatoren, simulatoren en CI, **niet op echte toestellen**. `forja.exe` is niet digitaal ondertekend: Windows kan een waarschuwing tonen; controleer de SHA256. Pictogram: `forja build --icon app.ico` zet het icoon van `.exe`- en `.dll`-bestanden op Windows (sleutel `icon` in `forja.proj`).
