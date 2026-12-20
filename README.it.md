# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** è un linguaggio di programmazione compilato di uso generale, "il C dell'era dell'IA": errori come valori, memoria esplicita, unità di misura, intervalli di valori, nessun garbage collector e una sintassi piccola progettata per gli agenti di IA. I file sorgente usano l'estensione `.fj`. Il compilatore è **scritto in Forja** e genera codice nativo x64 (`.exe`, ELF, DLL), WebAssembly (WASI), Android ARM64 e iOS ARM64.

**Sito web: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja in una pagina (in inglese): https://forjalanguage.online/en/learn.html** — sintassi, dodici programmi completi con output reale, riga di comando, codici di errore e limiti. Testo semplice: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## Avvio rapido (Windows x64)

`bin/windows-x64/forja.exe` è un unico file autonomo: la libreria standard, la specifica del linguaggio e il runtime sono incorporati al suo interno. Non serve installare nulla né avere gcc.

**Cartella di installazione suggerita: `C:\DESENVOLVIMENTO\FORJA`.** Può essere un'altra: cambia il percorso nei comandi seguenti.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**Aggiungi `forja.exe` al `PATH` di Windows** (una volta, solo per il tuo utente, senza amministratore), così `forja` funziona in qualsiasi cartella:

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` deve mostrare `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`; i terminali già aperti vanno riaperti. Hai scaricato lo ZIP invece di clonare? Metti il suo contenuto direttamente in `C:\DESENVOLVIMENTO\FORJA`. Hai scaricato solo `forja.exe` dalle Releases? Salvalo in `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`.

Dalla 0.48.0 la riga di comando è in inglese (`--help`, `spec --card`, `explain`, `fix --apply`). Le forme in portoghese (`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`) continuano a funzionare. I messaggi del compilatore sono in portoghese.

## Sintassi in breve

Dalla 0.54.0 la sintassi è v2.0 (Linguagem v2.0), lo standard: somiglia a C e PHP, ma non è né l'uno né l'altro. I file senza il marcatore `/* forja v2 */` sulla riga 1 sono v2; il marcatore è facoltativo.

- Le istruzioni terminano con `;`. I blocchi usano sempre le graffe; `if`, `while`, `for` e `switch` hanno la condizione tra parentesi: `if (c) { }`.
- I tipi vanno prima: `int n = 1;`, `str s = "a";`. I puntatori sono `*T`: `&x` prende l'indirizzo e `*p` lo legge.
- `const` non cambia mai (a livello globale richiede un tipo); `var a = 1;` è mutabile con tipo dedotto; `i32 n = 0;` è mutabile con tipo.
- Gli operatori logici sono `&&`, `||`, `!`. Quelli sui bit sono `&`, `|`, `^`, `~`, `<<`, `>>`. Non esistono `and`, `or` né `not`.
- Gli errori sono valori: `T ! E` significa "un valore oppure un errore". Usa `try` per propagare, `or_else` per un valore predefinito e `switch (var r = f())` per gestire entrambi i casi.
- I valori opzionali sono `?T`; il valore vuoto è `none`.
- Nessuna conversione implicita: usa `as`.
- La memoria è esplicita: si alloca con `alloc: heap`, si rilascia con `delete`, di solito tramite `defer`.
- La nomenclatura è imposta dal compilatore: tipi e unità in `PascalCase`, costanti in `UPPER_CASE`, il resto in `snake_case`. I commenti sono `//` o `/* */`.

### Migrazione dalla sintassi vecchia

La sintassi vecchia (v1, usata fino alla 0.53.0) ha `proc`, `let`, `x: T`, `^T`, `for x in`, `and` / `or` / `not` e nessun punto e virgola; non è più quella predefinita. Converti un file o un'intera cartella con `forja migrate --syntax v2 <file|folder> --apply` (senza `--apply` mostra solo cosa cambierebbe). Se il compilatore segnala "sintaxe antiga", esegui questo comando.

## Esempi

Ogni esempio qui sotto è un programma completo.

### Ciao, valori predefiniti e argomenti con nome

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

### Errori come valori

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

### Unità di misura e intervalli di valori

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

### Cicli, `defer` e test integrati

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

### Chiamare funzioni C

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

### Contare parole con una mappa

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

### Debug con gdb

Una build senza `--release` mantiene le informazioni di debug. Il programma completo si trova in [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj):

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

Salvalo come `squares.fj`, poi compilalo e aprilo con `gdb`, sostituendo la cartella con la tua:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

L'eseguibile registra i percorsi dei sorgenti relativi alla cartella del file principale, mai il percorso completo sul tuo disco. Se `gdb` viene avviato in un'altra cartella, indicala con `directory`; avviato dentro quella cartella, non serve nulla. Un percorso con spazi va tra virgolette quando lo digiti in `gdb`: `directory "C:/my projects/app"`. Su Windows la build scrive anche `demo.pdb`, che conserva il percorso completo per il debugger sulla tua macchina: non distribuirlo. Per consegnare un programma ad altri, compilalo con `--release`.

## Documentazione

I documenti qui sotto sono scritti in portoghese (pt-BR); codice, parole chiave e identificatori sono ASCII.

| File | Contenuto |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | scheda di sintassi per argomento |
| [`language/doc/spec.txt`](language/doc/spec.txt) | specifica del linguaggio |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | ricette |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | esempi |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | note di migrazione |
| [`examples/`](examples/) | piccoli programmi di esempio |
| [`language/exemplos_libs/`](language/exemplos_libs/) | esempi con librerie |

## Cosa c'è qui

| Percorso | Contenuto |
|---|---|
| `bin/windows-x64/forja.exe` | il compilatore (con `SHA256SUMS.txt`) |
| `language/forja_fj/` | **il codice sorgente del compilatore, scritto in Forja** |
| `language/doc/` | specifica, scheda di sintassi, ricette |
| `language/std/`, `language/vendor/` | libreria standard e wrapper per librerie C |
| `examples/`, `language/exemplos_libs/` | programmi di esempio |
| `language/tests/`, `language/benchmark/` | test e benchmark IA |
| `language/semente/`, `language/semente_c/` | bootstrap del compilatore |

## Librerie e relativi esempi

Le librerie C precompilate (`.a`/`.dll`, usate da `vendor:*`) e la libreria C musl usata dalle build per Linux si trovano nella pagina **Releases**, non in git. Dopo aver clonato il repository, esegui una sola volta questo comando in PowerShell, nella cartella del repository:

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

`import "vendor:..."` cerca una cartella `vendor` accanto al file principale. Per questo serve la junction; fai lo stesso (oppure copia `language\vendor`) nel tuo progetto. Esegui gli esempi dall'interno di `language\exemplos_libs`; il commento in cima a ciascuno indica come compilarlo e dove si trova l'output atteso.

**Esempio di app desktop (Windows x64): `language/exemplos_libs/app_desktop/`.** Un'app completa fatta di una finestra HTML/CSS/JS (WebView2, Bootstrap) e di codice Forja nativo con SQLite, un ponte JS a una sola funzione, un server MCP e un self-test, compilata in un unico piccolo `.exe`: ciò che fa un'app Electron + Node.js, senza Node.js. Ha una junction `vendor` propria (lo stesso comando, con `app_desktop` nel percorso) e un `README.txt`; la spiegazione, con una demo dal vivo, è su [forjalanguage.online/it/desktop.html](https://forjalanguage.online/it/desktop.html).

Le finestre di dialogo native in stile SweetAlert2 (messaggi, conferma, testo, elenco, pulsanti di opzione, casella di controllo, testo su più righe) arrivano con `vendor:swal`, solo Windows; esempio in `language/exemplos_libs/swal_basico.fj`. Dalla 0.50.2 il pacchetto controlla anche un campo prima della chiusura, mostra un suggerimento in un campo vuoto, fa scorrere i messaggi lunghi, accetta fino a sei pulsanti con etichette e colori propri e aggiunge un pulsante di chiusura, un riquadro a tempo con barra di avanzamento, un piè di pagina, un'immagine, passaggi di avanzamento e avvisi toast che non prendono il focus. Costruisci il riquadro con `swal.cartao_padrao`, imposta i suoi campi e richiama `swal.disparar`.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**Server di test locali ed e-mail (Python 3).** Questi sei esempi (`http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local`, `mail_mime`) vengono eseguiti tramite uno script che avvia da sé il server di test. Quelli che usano TLS (`https_local`, `smtp_local`, `imap_local`, `pop3_local`) richiedono prima i certificati di test: esegui `language/tests/rede/certs/gerar_certs.sh` in Git Bash (vedi la sua intestazione). Dalla cartella del repository:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` e `baixar_https` richiedono internet. `mariadb_conexao` e `postgres_conexao` funzionano anche senza un server di database (segnalano il fallimento della connessione); per eseguire i loro `.exe`, copia accanto ad essi le DLL elencate nei commenti.

**Linux.** Compila su Windows ed esegui su Linux (qui tramite WSL), dall'interno di `language\exemplos_libs`:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

Solo Windows per ora: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, e la DLL di `hot_reload`.

## Per gli agenti di IA

Leggi [`CLAUDE.md`](CLAUDE.md): indica dove trovare sintassi ed esempi, i comandi, come ricompilare il compilatore e ciò che non è ancora stato dimostrato.

## Licenza e uso dell'IA

[Apache-2.0 with the LLVM exception](LICENSE) (`Apache-2.0 WITH LLVM-exception`): puoi scaricare, usare, modificare e redistribuire, anche commercialmente. I programmi che compili con Forja sono tuoi e possono essere distribuiti senza gli avvisi del runtime incorporato.

**L'uso dell'intelligenza artificiale è espressamente consentito**: persone e IA (Claude, ChatGPT, Gemini, modelli aperti...) possono scaricare, leggere e apprendere da questo repository, addestrare modelli su di esso e generare codice Forja, senza chiedere autorizzazione. Vedi il [`NOTICE`](NOTICE).

Le librerie di terze parti mantengono le proprie licenze: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## Stato

Compilatore **0.54.0**, linguaggio **v2.0**. Su Windows: `run`, `test`, `build`. I target ARM64/Android e iOS sono stati verificati su emulatori, simulatori e CI, **non su dispositivi reali**. `forja.exe` non è firmato digitalmente: Windows potrebbe avvisare; verifica lo SHA256. Icona: `forja build --icon app.ico` imposta l'icona di `.exe` e `.dll` su Windows (chiave `icon` in `forja.proj`).
