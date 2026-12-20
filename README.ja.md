# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** は汎用のコンパイル型プログラミング言語で、「AI時代のC」を掲げています。エラーは値、メモリは明示的、度量単位と値の範囲を備え、ガベージコレクタはなく、AIエージェント向けに設計された小さな文法を持ちます。ソースファイルの拡張子は `.fj` です。コンパイラは **Forja で書かれており**、ネイティブ x64 コード（`.exe`、ELF、DLL）、WebAssembly（WASI）、Android ARM64、iOS ARM64 を生成します。

**ウェブサイト: https://forjalanguage.online/**（pt-BR、pt-PT、en、es、de、nl、sv、no、fr、it、ja、zh、ko、ru、uk、he）

**Forja の 1 ページ概要（英語）: https://forjalanguage.online/en/learn.html**。文法、実際の出力を伴う12の完全なプログラム、コマンドライン、エラーコードと制限が載っています。プレーンテキスト版は [llms-full.txt](https://forjalanguage.online/llms-full.txt) です。

## クイックスタート（Windows x64）

`bin/windows-x64/forja.exe` は自己完結した単一ファイルです。標準ライブラリ、言語仕様、ランタイムが内蔵されています。インストーラーは不要で、gcc も必要ありません。

**推奨インストール先: `C:\DESENVOLVIMENTO\FORJA`。** 別のフォルダでもかまいません。その場合は以下のコマンドのパスを置き換えてください。

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**`forja.exe` を Windows の `PATH` に追加します**（一度だけ、自分のユーザーのみ、管理者権限は不要）。これでどのフォルダでも `forja` が使えます。

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` で `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe` が表示されれば完了です。すでに開いていたターミナルは開き直してください。クローンせず ZIP をダウンロードした場合は、中身を `C:\DESENVOLVIMENTO\FORJA` の直下に置いてください。Releases から `forja.exe` だけをダウンロードした場合は、`C:\DESENVOLVIMENTO\FORJA\bin\windows-x64` に保存してください。

0.48.0 以降、コマンドラインは英語です（`--help`、`spec --card`、`explain`、`fix --apply`）。ポルトガル語の表記（`--ajuda`、`spec --cartao`、`explicar`、`corrigir --aplicar`）も引き続き使えます。コンパイラのメッセージはポルトガル語です。

## 文法の概要

0.54.0 以降、構文は v2.0（Linguagem v2.0）が標準です。C と PHP に似ていますが、どちらでもありません。1行目に `/* forja v2 */` の印がないファイルは v2 として扱われます。印は省略できます。

- 文は `;` で終わります。ブロックは必ず波括弧を使い、`if`、`while`、`for`、`switch` の条件は括弧で囲みます: `if (c) { }`。
- 型は前に書きます: `int n = 1;`、`str s = "a";`。ポインタは `*T` です。`&x` でアドレスを取り、`*p` で読みます。
- `const` は変わりません（トップレベルでは型の指定が必要）。`var a = 1;` は型推論付きの可変変数、`i32 n = 0;` は型付きの可変変数です。
- 論理演算子は `&&`、`||`、`!` です。ビット演算子は `&`、`|`、`^`、`~`、`<<`、`>>` です。`and`、`or`、`not` はありません。
- エラーは値です。`T ! E` は「値またはエラー」を意味します。`try` で伝播させ、`or_else` で既定値を与え、`switch (var r = f())` で両方を処理します。
- オプション値は `?T`、空の値は `none` です。
- 暗黙の型変換はありません。`as` を使ってください。
- メモリは明示的です。`alloc: heap` で確保し、`delete` で解放します。通常は `defer` と組み合わせます。
- 命名はコンパイラが強制します。型と単位は `PascalCase`、定数は `UPPER_CASE`、その他は `snake_case` です。コメントは `//` または `/* */` です。

### 古い構文からの移行

古い構文（v1、0.53.0 まで使用）は `proc`、`let`、`x: T`、`^T`、`for x in`、`and` / `or` / `not` を使い、セミコロンがありません。もう標準ではありません。`forja migrate --syntax v2 <file|folder> --apply` でファイルまたはフォルダ全体を変換できます（`--apply` を付けないと変更内容の表示のみ）。コンパイラが「sintaxe antiga」と報告したら、このコマンドを実行してください。

## 例

以下の各例はすべて完全なプログラムです。

### こんにちは・既定値・名前付き引数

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

### エラーは値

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

### 単位と値の範囲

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

### ループ、`defer`、組み込みテスト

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

### C関数の呼び出し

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

### マップで単語を数える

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

### gdb でのデバッグ

`--release` を付けないビルドはデバッグ情報を保持します。プログラム全体は [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj) にあります：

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

`squares.fj` として保存し、ビルドして `gdb` で開きます。フォルダは自分のものに置き換えてください：

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

実行ファイルには、ソースのパスがメインファイルのフォルダからの相対パスで記録され、ディスク上の完全なパスが記録されることはありません。別のフォルダで `gdb` を起動した場合は、`directory` でプロジェクトのフォルダを指定してください（`gdb` 内で入力する際、スペースを含むパスは引用符で囲みます）。そのフォルダ内で起動すれば、何も指定する必要はありません。Windows では、ビルドによって `demo.pdb` も生成されます。これは自分のマシンでデバッグするための完全なパスを保持するもので、配布しないでください。他の人にプログラムを渡す場合は、`--release` を付けてビルドしてください。

## ドキュメント

以下のドキュメントは葡萄牙語（pt-BR）で書かれています。コード、キーワード、識別子は ASCII です。

| ファイル | 内容 |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | 文法カード（トピック別） |
| [`language/doc/spec.txt`](language/doc/spec.txt) | 言語仕様 |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | レシピ（実用例集） |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | 例 |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | 移行メモ |
| [`examples/`](examples/) | 小さなサンプルプログラム |
| [`language/exemplos_libs/`](language/exemplos_libs/) | ライブラリを使う例 |

## このリポジトリの内容

| パス | 内容 |
|---|---|
| `bin/windows-x64/forja.exe` | コンパイラ（`SHA256SUMS.txt` 付き） |
| `language/forja_fj/` | **コンパイラのソースコード（Forja で記述）** |
| `language/doc/` | 仕様、文法カード、レシピ |
| `language/std/`, `language/vendor/` | 標準ライブラリと C ライブラリのラッパー |
| `examples/`, `language/exemplos_libs/` | サンプルプログラム |
| `language/tests/`, `language/benchmark/` | テストと AI ベンチマーク |
| `language/semente/`, `language/semente_c/` | コンパイラのブートストラップ |

## ライブラリとその例

事前ビルド済みの C ライブラリ（`.a`/`.dll`、`vendor:*` で使用）と、Linux ビルドで使われる musl C ライブラリは git ではなく **Releases** ページにあります。クローンした後、リポジトリのフォルダで PowerShell から次を一度実行してください：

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

`import "vendor:..."` はメインファイルの隣にある `vendor` フォルダを探します。そのためジャンクションが必要です。自分のプロジェクトでも同じように（または `language\vendor` をコピーして）ください。例は `language\exemplos_libs` の中から実行してください。各例の先頭のコメントに、ビルド方法と期待される出力の場所が書かれています。

**デスクトップアプリの例（Windows x64）: `language/exemplos_libs/app_desktop/`。** HTML/CSS/JS のウィンドウ（WebView2、Bootstrap）と、SQLite・1 関数だけの JS ブリッジ・MCP サーバー・セルフテストを備えたネイティブ Forja コードからなる完全なアプリで、小さな `.exe` 1 つにビルドされます。Node.js なしで Electron + Node.js アプリと同じことができます。独自の `vendor` ジャンクション（同じコマンドで、パスに `app_desktop` を含む）と `README.txt` があります。ライブデモ付きの解説は [forjalanguage.online/ja/desktop.html](https://forjalanguage.online/ja/desktop.html) にあります。

SweetAlert2 風のネイティブダイアログ（メッセージ、確認、テキスト、リスト、ラジオボタン、チェックボックス、複数行テキスト）は `vendor:swal` で使えます。Windows のみ。例は `language/exemplos_libs/swal_basico.fj` にあります。0.50.2 から、パッケージは閉じる前にフィールドを検査し、空のフィールドに入力のヒントを表示し、長いメッセージをスクロールし、独自のラベルと色を付けた最大 6 個のボタンを受け付けます。さらに、閉じるボタン、進捗バー付きの時間制限ダイアログ、フッター、画像、進行ステップ、フォーカスを奪わないトースト通知を追加します。ダイアログは `swal.cartao_padrao` で作成し、フィールドを設定してから `swal.disparar` を呼び出します。

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**ローカルテストサーバーとメール（Python 3）。** `http_local`、`https_local`、`smtp_local`、`imap_local`、`pop3_local`、`mail_mime` は、テストサーバーを自動で起動するスクリプトを通じて実行されます。TLS を使うもの（`https_local`、`smtp_local`、`imap_local`、`pop3_local`）には、先にテスト証明書が必要です。Git Bash で `language/tests/rede/certs/gerar_certs.sh` を実行してください（ヘッダーを参照）。リポジトリのフォルダから：

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` と `baixar_https` にはインターネット接続が必要です。`mariadb_conexao` と `postgres_conexao` はデータベースサーバーがなくても動作します（接続の失敗を報告します）。それらの `.exe` を実行するには、コメントに記載された DLL を隣にコピーしてください。

**Linux。** Windows でビルドし、Linux で実行します（ここでは WSL を使用）。`language\exemplos_libs` の中から：

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

現時点で Windows のみ対応：`raylib_basico`、`audio_basico`、`fisica2d_basico`、`win32_basico`、`mariadb_conexao`、`postgres_conexao`、`baixar_https`、そして `hot_reload` の DLL。

## AI エージェント向け

[`CLAUDE.md`](CLAUDE.md) を読んでください。文法と例の場所、コマンド、コンパイラの再ビルド方法、まだ証明されていない事項が書かれています。

## ライセンスと AI の利用

[Apache-2.0 with the LLVM exception](LICENSE)（`Apache-2.0 WITH LLVM-exception`）：ダウンロード、使用、改変、再配布（商用利用を含む）が可能です。Forja でビルドしたプログラムはあなたのものであり、埋め込みランタイムの告知を付けずに配布できます。

**人工知能による利用は明示的に許可されています**：人や AI（Claude、ChatGPT、Gemini、オープンモデル……）は、このリポジトリをダウンロード、閲覧、学習し、モデルの訓練に使い、また Forja のコードを生成できます。許可を求める必要はありません。[`NOTICE`](NOTICE) を参照してください。

サードパーティのライブラリはそれぞれのライセンスを保持します：[`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt)。

## ステータス

コンパイラ **0.54.0**、言語 **v2.0**。Windows では `run`、`test`、`build` が使えます。ARM64/Android と iOS のターゲットはエミュレータ、シミュレータ、CI で検証済みですが、**実機では検証していません**。`forja.exe` はコードサイニングされていないため、Windows が警告を出すことがあります。SHA256 を確認してください。 アイコン: `forja build --icon app.ico` で Windows の `.exe` と `.dll` にアイコンを設定します（`forja.proj` のキー `icon`）。
