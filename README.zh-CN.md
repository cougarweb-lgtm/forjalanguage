# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja** 是一门通用编译型编程语言，号称“AI 时代的 C”：错误即值、显式内存、度量单位、取值范围、没有垃圾回收器，并拥有专为 AI 智能体设计的小巧语法。源文件使用 `.fj` 扩展名。编译器**用 Forja 编写**，可生成原生 x64 代码（`.exe`、ELF、DLL）、WebAssembly（WASI）、Android ARM64 和 iOS ARM64。

**网站：https://forjalanguage.online/**（pt-BR、pt-PT、en、es、de、nl、sv、no、fr、it、ja、zh、ko、ru、uk、he）

**Forja 单页介绍（英文）：https://forjalanguage.online/en/learn.html**，包含语法、十二个完整的真实输出程序、命令行、错误码和限制。纯文本版本：[llms-full.txt](https://forjalanguage.online/llms-full.txt)。

## 快速开始（Windows x64）

`bin/windows-x64/forja.exe` 是一个独立的单文件：标准库、语言规范和运行时都已内嵌其中。无需安装程序，也无需 gcc。

**建议安装目录：`C:\DESENVOLVIMENTO\FORJA`。** 也可以使用其他目录，只需替换下面命令中的路径。

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**把 `forja.exe` 加入 Windows 的 `PATH`**（只需一次，仅针对当前用户，无需管理员权限），这样在任何目录都能使用 `forja`：

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja` 应显示 `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`；已经打开的终端需要重新打开。如果下载的是 ZIP 而不是克隆，请把其中的内容直接放到 `C:\DESENVOLVIMENTO\FORJA`。如果只从 Releases 下载了 `forja.exe`，请保存到 `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`。

自 0.48.0 起，命令行采用英文（`--help`、`spec --card`、`explain`、`fix --apply`）。葡萄牙语形式（`--ajuda`、`spec --cartao`、`explicar`、`corrigir --aplicar`）仍然有效。编译器消息为葡萄牙语。

## 语法速览

自 0.54.0 起，语法为 v2.0（Linguagem v2.0），即默认语法：它类似 C 和 PHP，但两者都不是。第 1 行没有 `/* forja v2 */` 标记的文件即为 v2；该标记可省略。

- 语句以 `;` 结束。代码块始终使用花括号；`if`、`while`、`for`、`switch` 的条件放在圆括号中：`if (c) { }`。
- 类型写在前面：`int n = 1;`、`str s = "a";`。指针为 `*T`：`&x` 取地址，`*p` 读取其值。
- `const` 永不改变（顶层必须带类型）；`var a = 1;` 是类型推断的可变变量；`i32 n = 0;` 是带类型的可变变量。
- 逻辑运算符为 `&&`、`||`、`!`。位运算符为 `&`、`|`、`^`、`~`、`<<`、`>>`。没有 `and`、`or`、`not`。
- 错误即值：`T ! E` 表示“一个值或一个错误”。用 `try` 向上传递，用 `or_else` 提供默认值，用 `switch (var r = f())` 同时处理两种情况。
- 可选值为 `?T`；空值为 `none`。
- 没有隐式转换：使用 `as`。
- 内存是显式的：用 `alloc: heap` 分配，用 `delete` 释放，通常配合 `defer` 使用。
- 命名由编译器强制执行：类型和单位使用 `PascalCase`，常量使用 `UPPER_CASE`，其余使用 `snake_case`。注释为 `//` 或 `/* */`。

### 从旧语法迁移

旧语法（v1，用到 0.53.0）使用 `proc`、`let`、`x: T`、`^T`、`for x in`、`and` / `or` / `not`，且没有分号；它不再是默认语法。用 `forja migrate --syntax v2 <file|folder> --apply` 转换一个文件或整个文件夹（不加 `--apply` 只显示将要改动的内容）。如果编译器提示 "sintaxe antiga"，请运行该命令。

## 示例

以下每个示例都是完整程序。

### 问候、默认参数与具名参数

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

### 错误即值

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

### 度量单位与取值范围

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

### 循环、`defer` 与内置测试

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

### 调用 C 函数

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

### 用映射统计单词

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

### 使用 gdb 调试

不带 `--release` 的构建会保留调试信息。完整程序见 [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj)：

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

将其保存为 `squares.fj`，然后构建并在 `gdb` 中打开，请把文件夹替换为您自己的：

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

可执行文件中记录的源文件路径相对于主文件所在的文件夹，从不包含您磁盘上的完整路径。如果在其他文件夹中启动 `gdb`，请用 `directory` 指定项目文件夹（在 `gdb` 内输入时，路径含空格需加引号）；在该文件夹内启动则无需任何设置。在 Windows 上，构建还会生成 `demo.pdb`，其中保留完整路径，供您在本机调试使用：请勿分发它。若要把程序交给他人，请使用 `--release` 构建。

## 文档

以下文档以葡萄牙语（pt-BR）撰写；代码、关键字和标识符均为 ASCII。

| 文件 | 内容 |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | 语法卡片（按主题） |
| [`language/doc/spec.txt`](language/doc/spec.txt) | 语言规范 |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | 实用配方 |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | 示例 |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | 迁移说明 |
| [`examples/`](examples/) | 小型示例程序 |
| [`language/exemplos_libs/`](language/exemplos_libs/) | 使用库的示例 |

## 目录结构

| 路径 | 内容 |
|---|---|
| `bin/windows-x64/forja.exe` | 编译器（附 `SHA256SUMS.txt`） |
| `language/forja_fj/` | **编译器源码，用 Forja 编写** |
| `language/doc/` | 规范、语法卡片、实用配方 |
| `language/std/`, `language/vendor/` | 标准库和 C 库封装 |
| `examples/`, `language/exemplos_libs/` | 示例程序 |
| `language/tests/`, `language/benchmark/` | 测试和 AI 基准 |
| `language/semente/`, `language/semente_c/` | 编译器自举（bootstrap） |

## 库及其示例

预编译的 C 库（`.a`/`.dll`，供 `vendor:*` 使用）以及 Linux 构建所用的 musl C 库位于 **Releases** 页面，而不在 git 中。克隆后，请在仓库文件夹中用 PowerShell 运行一次以下命令：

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

`import "vendor:..."` 会在主文件旁边查找 `vendor` 文件夹，因此需要这个连接点（junction）。在您自己的项目中也请照做（或复制 `language\vendor`）。请在 `language\exemplos_libs` 内运行示例；每个示例顶部的注释说明了如何构建，以及预期输出位于何处。

**桌面应用示例（Windows x64）：`language/exemplos_libs/app_desktop/`。** 这是一个完整的应用，由 HTML/CSS/JS 窗口（WebView2、Bootstrap）和原生 Forja 代码组成，包含 SQLite、一个只有一个函数的 JS 桥接、一个 MCP 服务器和一个自检，并构建为一个小型 `.exe`：相当于 Electron + Node.js 应用所做的事，但无需 Node.js。它有自己的 `vendor` 目录联接（同样的命令，路径中含 `app_desktop`）和一个 `README.txt`；附带实时演示的说明位于 [forjalanguage.online/zh/desktop.html](https://forjalanguage.online/zh/desktop.html)。

SweetAlert2 风格的原生对话框（消息、确认、文本、列表、单选按钮、复选框、多行文本）随 `vendor:swal` 提供，仅限 Windows；示例见 `language/exemplos_libs/swal_basico.fj`。自 0.50.2 起，该包还会在关闭前检查字段，在空字段内显示提示，滚动长消息，支持最多六个带自定义标签和颜色的按钮，并新增关闭按钮、带进度条的定时框、页脚、图片、进度步骤，以及不抢占焦点的 toast 通知。使用 `swal.cartao_padrao` 构建对话框，设置其字段，然后调用 `swal.disparar`。

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**本地测试服务器与电子邮件（Python 3）。** `http_local`、`https_local`、`smtp_local`、`imap_local`、`pop3_local` 和 `mail_mime` 通过一个脚本运行，该脚本会自动启动测试服务器。使用 TLS 的示例（`https_local`、`smtp_local`、`imap_local`、`pop3_local`）需要先生成测试证书：在 Git Bash 中运行 `language/tests/rede/certs/gerar_certs.sh`（参见其文件头）。在仓库文件夹中执行：

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https` 和 `baixar_https` 需要互联网。`mariadb_conexao` 和 `postgres_conexao` 在没有数据库服务器时也能运行（它们会报告连接失败）；要运行它们的 `.exe`，请把注释中列出的 DLL 复制到其旁边。

**Linux。** 在 Windows 上编译，在 Linux 上运行（此处通过 WSL），请在 `language\exemplos_libs` 内执行：

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

目前仅限 Windows：`raylib_basico`、`audio_basico`、`fisica2d_basico`、`win32_basico`、`mariadb_conexao`、`postgres_conexao`、`baixar_https`，以及 `hot_reload` 的 DLL。

## 面向 AI 智能体

请阅读 [`CLAUDE.md`](CLAUDE.md)：其中说明了语法和示例的位置、命令、如何重新编译编译器，以及尚未被证明的内容。

## 许可证与 AI 使用

[Apache-2.0 with the LLVM exception](LICENSE)（`Apache-2.0 WITH LLVM-exception`）：您可以下载、使用、修改和再分发，包括用于商业目的。您用 Forja 编译的程序归您所有，可以在不附带嵌入式运行时通知的情况下分发。

**明确允许人工智能使用本项目**：人和 AI（Claude、ChatGPT、Gemini、开放模型……）均可下载、阅读、从中学习，并利用此仓库训练模型，以及生成 Forja 代码，无需事先请求授权。参见 [`NOTICE`](NOTICE)。

第三方库保留其各自的许可证：[`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt)。

## 状态

编译器 **0.54.0**，语言 **v2.0**。在 Windows 上：`run`、`test`、`build`。ARM64/Android 和 iOS 目标已在模拟器、仿真器和 CI 中验证，**尚未在真实设备上验证**。`forja.exe` 没有数字签名：Windows 可能会发出警告，请核对 SHA256。 图标：`forja build --icon app.ico` 为 Windows 上的 `.exe` 和 `.dll` 设置图标（`forja.proj` 中的 `icon` 键）。
