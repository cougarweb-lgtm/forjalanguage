# Forja Language

🌐 [English · Português (Brasil)](README.md) · [Português (Portugal)](README.pt-PT.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Norsk](README.no.md) · [日本語](README.ja.md) · [中文](README.zh-CN.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [עברית](README.he.md)

**Forja**는 범용 컴파일 프로그래밍 언어이며, "AI 시대의 C"입니다. 값으로서의 오류, 명시적 메모리, 측정 단위, 값 범위, 가비지 컬렉터 없음, 그리고 AI 에이전트를 위해 설계된 작은 문법을 갖췄습니다. 소스 파일의 확장자는 `.fj`입니다. 컴파일러는 **Forja로 작성**되었으며, 네이티브 x64 코드(`.exe`, ELF, DLL), WebAssembly(WASI), Android ARM64, iOS ARM64를 생성합니다.

**웹사이트: https://forjalanguage.online/** (pt-BR, pt-PT, en, es, de, nl, sv, no, fr, it, ja, zh, ko, ru, uk, he)

**Forja 한 페이지 요약 (영어): https://forjalanguage.online/en/learn.html** — 문법, 실제 출력이 있는 완전한 프로그램 12개, 명령줄, 오류 코드와 한계를 다룹니다. 일반 텍스트: [llms-full.txt](https://forjalanguage.online/llms-full.txt).

## 빠른 시작 (Windows x64)

`bin/windows-x64/forja.exe`는 하나의 독립 실행 파일입니다. 표준 라이브러리, 언어 명세, 런타임이 모두 그 안에 들어 있습니다. 설치 프로그램이나 gcc는 필요 없습니다.

**권장 설치 폴더: `C:\DESENVOLVIMENTO\FORJA`.** 다른 폴더를 써도 되며, 그럴 때는 아래 명령의 경로를 바꾸세요.

```powershell
git clone https://github.com/cougarweb-lgtm/forjalanguage C:\DESENVOLVIMENTO\FORJA
cd C:\DESENVOLVIMENTO\FORJA
.\bin\windows-x64\forja.exe --version
.\bin\windows-x64\forja.exe run examples\01_hello.fj
.\bin\windows-x64\forja.exe test examples\04_defer_and_tests.fj
.\bin\windows-x64\forja.exe spec --card
```

**`forja.exe`를 Windows `PATH`에 추가하세요** (한 번만, 현재 사용자에게만, 관리자 권한 불필요). 그러면 어느 폴더에서나 `forja`를 실행할 수 있습니다.

```powershell
$dir = 'C:\DESENVOLVIMENTO\FORJA\bin\windows-x64'
$old = (Get-Item HKCU:\Environment).GetValue('Path', '', 'DoNotExpandEnvironmentNames')
if (($old -split ';') -notcontains $dir) { Set-ItemProperty HKCU:\Environment Path ("$old;$dir".Trim(';')) -Type ExpandString }
[Environment]::SetEnvironmentVariable('FORJA_REFRESH', $null, 'User')  # tells Windows that the variables changed
$env:Path = "$env:Path;$dir"
where.exe forja
```

`where.exe forja`는 `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64\forja.exe`를 표시해야 합니다. 이미 열려 있던 터미널은 다시 열어야 합니다. 클론 대신 ZIP을 내려받았다면 그 내용을 `C:\DESENVOLVIMENTO\FORJA` 바로 아래에 두세요. Releases에서 `forja.exe`만 내려받았다면 `C:\DESENVOLVIMENTO\FORJA\bin\windows-x64`에 저장하세요.

0.48.0부터 명령줄은 영어를 기본으로 합니다(`--help`, `spec --card`, `explain`, `fix --apply`). 포르투갈어 형식(`--ajuda`, `spec --cartao`, `explicar`, `corrigir --aplicar`)도 계속 동작합니다. 컴파일러 메시지는 포르투갈어로 출력됩니다.

## 문법 한눈에 보기

- 한 줄에 문장 하나를 씁니다. 블록은 항상 중괄호를 사용하고, 세미콜론이 없으며, `if` / `while` / `for` 조건에 괄호를 씌우지 않습니다.
- `let`은 불변, `var`는 가변입니다. `const`는 타입을 반드시 명시해야 합니다.
- 논리 연산자는 `and`, `or`, `not`입니다. `&&`, `||`, `!`는 없습니다.
- 오류는 값입니다: `T ! E`는 "값 또는 오류"를 뜻합니다. `try`로 오류를 전달하고, `or_else`로 기본값을 주며, `switch`로 두 경우를 모두 처리합니다.
- 옵셔널 값은 `?T`이며, 빈 값은 `none`입니다.
- 암묵적 변환은 없습니다. `as`를 사용하십시오.
- 메모리는 명시적입니다: `alloc = heap`으로 할당하고, `delete`로 해제하며, 보통 `defer`와 함께 씁니다.
- 명명 규칙은 컴파일러가 강제합니다: 타입과 단위는 `PascalCase`, 상수는 `UPPER_CASE`, 나머지는 `snake_case`입니다. 주석은 `//`만 가능합니다.

## 예제

아래의 모든 예제는 완전한 프로그램입니다.

### 기본값과 이름 있는 인자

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

### 값으로서의 오류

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

### 측정 단위와 값 범위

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

### 반복문, `defer`와 내장 테스트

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

### C 함수 호출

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

### 맵으로 단어 세기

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

### gdb로 디버깅

`--release` 없이 빌드하면 디버그 정보가 유지됩니다. 전체 프로그램은 [`examples/07_debug_with_gdb.fj`](examples/07_debug_with_gdb.fj)에 있습니다:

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

이 코드를 `squares.fj`로 저장한 뒤, 아래 폴더 경로를 자신의 프로젝트 폴더로 바꿔서 빌드하고 `gdb`로 여십시오:

```powershell
forja build squares.fj -o demo.exe
gdb -ex "directory C:/path/to/project" -ex "break squares.fj:3" -ex "run" demo.exe
```

실행 파일은 소스 경로를 주 파일 폴더 기준의 상대 경로로 기록하며, 디스크의 전체 경로는 절대 기록하지 않습니다. `gdb`를 다른 폴더에서 시작하면 `directory`로 프로젝트 폴더를 지정하십시오. 그 폴더 안에서 시작하면 아무것도 필요하지 않습니다. `gdb` 안에서 공백이 있는 경로는 따옴표로 묶습니다: `directory "C:/my projects/app"`. Windows에서는 빌드할 때 `demo.pdb`도 생성되는데, 이 파일은 자신의 컴퓨터에서 디버깅하기 위해 전체 경로를 담고 있으므로 배포하지 마십시오. 다른 사람에게 프로그램을 전달하려면 `--release`로 컴파일하십시오.

## 문서

아래 문서들은 포르투갈어(pt-BR)로 작성되어 있습니다. 코드, 키워드, 식별자는 ASCII입니다.

| 파일 | 내용 |
|---|---|
| [`language/doc/cartao.txt`](language/doc/cartao.txt) | 주제별 문법 카드 |
| [`language/doc/spec.txt`](language/doc/spec.txt) | 언어 명세 |
| [`language/doc/receitas.txt`](language/doc/receitas.txt) | 레시피 |
| [`language/doc/exemplos.txt`](language/doc/exemplos.txt) | 예제 |
| [`language/doc/migracao.txt`](language/doc/migracao.txt) | 마이그레이션 노트 |
| [`examples/`](examples/) | 작은 예제 프로그램 |
| [`language/exemplos_libs/`](language/exemplos_libs/) | 라이브러리를 사용하는 예제 |

## 저장소 구성

| 경로 | 내용 |
|---|---|
| `bin/windows-x64/forja.exe` | 컴파일러 (`SHA256SUMS.txt`와 함께) |
| `language/forja_fj/` | **컴파일러 소스 코드, Forja로 작성** |
| `language/doc/` | 명세, 문법 카드, 레시피 |
| `language/std/`, `language/vendor/` | 표준 라이브러리와 C 라이브러리 래퍼 |
| `examples/`, `language/exemplos_libs/` | 예제 프로그램 |
| `language/tests/`, `language/benchmark/` | 테스트와 AI 벤치마크 |
| `language/semente/`, `language/semente_c/` | 컴파일러 부트스트랩 |

## 라이브러리와 예제

미리 빌드된 C 라이브러리(`.a`/`.dll`, `vendor:*`가 사용)와 Linux 빌드에 쓰이는 musl C 라이브러리는 git이 아니라 **Releases** 페이지에 있습니다. 저장소를 클론한 뒤, 저장소 폴더에서 PowerShell로 다음을 한 번 실행하십시오:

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

`import "vendor:..."`는 주 파일 옆의 `vendor` 폴더를 찾습니다. 그래서 정션(junction)이 필요하며, 자신의 프로젝트에서도 같은 방식으로 하거나 `language\vendor`를 복사하십시오. 예제는 `language\exemplos_libs` 안에서 실행하십시오. 각 파일 맨 위의 주석에 빌드 방법과 기대 출력의 위치가 적혀 있습니다.

**데스크톱 앱 예제 (Windows x64): `language/exemplos_libs/app_desktop/`.** HTML/CSS/JS 창(WebView2, Bootstrap)과 SQLite, 함수 하나짜리 JS 브리지, MCP 서버, 자가 테스트를 갖춘 네이티브 Forja 코드로 이루어진 완전한 앱이며, 작은 `.exe` 하나로 빌드됩니다. Node.js 없이 Electron + Node.js 앱이 하는 일을 합니다. 자체 `vendor` 정션(같은 명령, 경로에 `app_desktop` 포함)과 `README.txt`가 있습니다. 라이브 데모가 포함된 설명은 [forjalanguage.online/ko/desktop.html](https://forjalanguage.online/ko/desktop.html)에 있습니다.

SweetAlert2 스타일의 네이티브 대화상자(메시지, 확인, 텍스트, 목록, 라디오 버튼, 체크박스, 여러 줄 텍스트)는 `vendor:swal`에 포함되어 있으며 Windows 전용입니다. 예제는 `language/exemplos_libs/swal_basico.fj`에 있습니다. 0.50.2부터 패키지는 닫기 전에 필드를 검사하고, 빈 필드 안에 힌트를 표시하며, 긴 메시지를 스크롤하고, 사용자 지정 라벨과 색상의 버튼을 최대 6개까지 받으며, 닫기 버튼, 진행 막대가 있는 시간 제한 상자, 바닥글, 이미지, 진행 단계, 포커스를 빼앗지 않는 토스트 알림을 추가합니다. `swal.cartao_padrao`로 상자를 만들고, 필드를 설정한 다음 `swal.disparar`를 호출하세요.

```powershell
New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
cd language\exemplos_libs\app_desktop
forja test test_app.fj
python build.py --forja "$PWD\..\..\..\bin\windows-x64\forja.exe"
```

**로컬 테스트 서버와 이메일 (Python 3).** 이 여섯 예제(`http_local`, `https_local`, `smtp_local`, `imap_local`, `pop3_local`, `mail_mime`)는 테스트 서버를 직접 띄우는 스크립트로 실행됩니다. TLS를 쓰는 예제(`https_local`, `smtp_local`, `imap_local`, `pop3_local`)는 먼저 테스트 인증서가 필요합니다: Git Bash에서 `language/tests/rede/certs/gerar_certs.sh`를 실행하십시오(스크립트 헤더 참조). 저장소 폴더에서:

```powershell
python language\exemplos_libs\verificar_libs.py --so mail_mime
```

`rede_https`와 `baixar_https`는 인터넷이 필요합니다. `mariadb_conexao`와 `postgres_conexao`는 데이터베이스 서버 없이도 실행되며(연결 실패를 보고합니다), 해당 `.exe`를 실행하려면 주석에 나열된 DLL을 옆에 복사하십시오.

**Linux.** Windows에서 빌드하고 Linux에서 실행합니다(여기서는 WSL을 통해). `language\exemplos_libs` 안에서:

```powershell
forja build --target x86_64-linux json_basico.fj -o json_basico.elf
wsl ./json_basico.elf
```

지금은 Windows에서만 동작합니다: `raylib_basico`, `audio_basico`, `fisica2d_basico`, `win32_basico`, `mariadb_conexao`, `postgres_conexao`, `baixar_https`, 그리고 `hot_reload`의 DLL.

## AI 에이전트를 위한 안내

[`CLAUDE.md`](CLAUDE.md)를 읽으십시오. 문법과 예제의 위치, 명령, 컴파일러를 다시 빌드하는 방법, 그리고 아직 증명되지 않은 것이 나와 있습니다.

## 라이선스와 AI 사용

[Apache-2.0 with the LLVM exception](LICENSE) (`Apache-2.0 WITH LLVM-exception`) 라이선스입니다. 다운로드, 사용, 수정, 재배포할 수 있으며 상업적 사용도 가능합니다. Forja로 컴파일한 프로그램은 여러분의 것이며, 내장 런타임의 고지 없이 배포할 수 있습니다.

**인공지능의 사용은 명시적으로 허용됩니다**: 사람과 AI(Claude, ChatGPT, Gemini, 오픈 모델 등)는 이 저장소를 허가 요청 없이 내려받고, 읽고, 학습하며, 이를 이용해 모델을 훈련시키고, Forja 코드를 생성할 수 있습니다. 자세한 내용은 [`NOTICE`](NOTICE)를 참조하십시오.

제3자 라이브러리는 자체 라이선스를 유지합니다: [`THIRD_PARTY_NOTICES.txt`](THIRD_PARTY_NOTICES.txt).

## 상태

컴파일러 **0.50.2**, 언어 **v1.14**. Windows에서는 `run`, `test`, `build`가 동작합니다. ARM64/Android와 iOS 타깃은 에뮬레이터, 시뮬레이터, CI에서 검증되었으며, **실물 기기에서는 검증되지 않았습니다**. `forja.exe`는 디지털 서명이 되어 있지 않으므로 Windows가 경고할 수 있습니다. SHA256을 확인하십시오. 아이콘: `forja build --icon app.ico`로 Windows의 `.exe`와 `.dll`에 아이콘을 지정합니다(`forja.proj`의 `icon` 키).
