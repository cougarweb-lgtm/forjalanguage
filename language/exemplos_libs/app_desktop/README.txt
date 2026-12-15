Forja Todo Example - a desktop app in Forja with WebView2 and SQLite
=====================================================================

A small to-do list that runs as ONE Windows executable written in Forja. The window is the
Microsoft WebView2 control that already ships with Windows 11, the page is HTML/CSS/JS embedded
in the .exe, and the data lives in a local SQLite file. The same command layer is also exposed
as an MCP server (--mcp), so an AI client can list and create tasks but never delete them.

It is the Forja answer to "Electron + Node.js": no Node runtime, no bundled Chromium, no
installer step for the runtime. Scope is deliberately small (about 800 lines of Forja, Python
and JavaScript) so the whole technique fits in one reading.

Architecture
------------

    +------------------------------ ForjaTodoExample.exe (one file) ------------------------------+
    |                                                                                            |
    |   app.fj            entry: --mcp | --selftest <out.json> | --db <path> | (window)           |
    |     |                                                                                      |
    |     +-- core/window.fj   opens WebView2 through vendor:webview/webview_dyn (the DLL is     |
    |     |                    embedded and extracted to %LOCALAPPDATA%\ForjaTodoExample\bin)     |
    |     |                    page = ui/index.html + app.css + bootstrap.min.css + app.js       |
    |     |                    (embedded with #load); JS calls window.call(command, args)        |
    |     |                                                                                      |
    |     +-- core/commands.fj  dispatch(context, request, arena) -> JSON envelope (pure)        |
    |     |                    request  = ["command", {args}]                                    |
    |     |                    envelope = {"ok":true,"data":...} | {"ok":false,"error":{...}}   |
    |     |                                                                                      |
    |     +-- core/db.fj        SQLite: WAL, busy_timeout, migration by PRAGMA user_version,     |
    |     |                    table task(id, title, done, created_at), placeholders only        |
    |     |                                                                                      |
    |     +-- core/mcp.fj       MCP over stdio (JSON-RPC 2.0, one message per line), allowlist    |
    |     |                    of 2 tools: tasks_list, tasks_create                              |
    |     +-- core/app_error.fj one error type: code (snake_case) + message                      |
    |                                                                                            |
    +--------------------------------------------------------------------------------------------+

Files
-----

    app.fj                 entry point (flags above)
    core/                  the package (import "core"): commands, db, mcp, window, app_error
    ui/                    index.html (template), app.css, app.js, selftest.js, bootstrap.min.css
    ui/LICENSE-bootstrap.txt   license of the embedded Bootstrap CSS (MIT)
    test_app.fj            forja tests of the command layer and the database (in-memory)
    test_mcp.fj            forja tests of the MCP layer
    test_mcp.py            end-to-end test: starts the .exe with --mcp and speaks JSON-RPC
    app.ico                icon of the .exe (original drawing, made with PIL; build.py passes it with --icon)
    build.py               builds the .exe (release, GUI subsystem) and a standalone browser page
    vendor\                junction or copy of language\vendor (see "Before you build"; not in git)

Before you build
----------------

1. Windows 10/11 x64, the Forja compiler (forja.exe), and Python 3 for build.py and test_mcp.py.
2. The WebView2 Runtime (already present on Windows 11).
3. A vendor\ folder NEXT TO app.fj (the Forja looks for "vendor:..." imports beside the main file). In a clone of
   the repository, first extract the vendor-libs zip of the Release (it brings language\vendor, with webview.dll and
   the licenses), then from the repository root, in PowerShell:
       New-Item -ItemType Junction -Path language\exemplos_libs\app_desktop\vendor -Target "$PWD\language\vendor"
   (or just copy language\vendor there). The line  const DLL: str = #load("vendor/webview.dll")  in core\window.fj
   embeds that DLL in the .exe, so the .exe you ship is a single file.

Compile, run, test
------------------

    forja check app.fj                         (silent and exit 0 = no diagnostics)
    forja test test_app.fj                     (10 tests, in-memory database, no window)
    forja test test_mcp.fj                     (7 tests, MCP answers)
    python build.py                            (release: build\ForjaTodoExample.exe, with app.ico as its icon, GUI subsystem)
    python build.py --dev                      (development build, with checks and debug info)
    build\ForjaTodoExample.exe                 (opens the window; data in %LOCALAPPDATA%\ForjaTodoExample\todo.db)
    build\ForjaTodoExample.exe --selftest out.json --db tmp.db
                                               (runs the page self-test; out.json is an array with one report;
                                                exit 0 = failed 0, exit 1 = some check failed)
    python test_mcp.py build\ForjaTodoExample.exe
                                               (end-to-end MCP check, exit 0 = all passed)

Standalone page for a plain browser
-----------------------------------

    python build.py --pagina preview.html

This writes the same page with the CSS and scripts inlined. Opened in a normal browser it has no
bridge, so app.js uses an in-memory stand-in with the same envelope contract (data is lost on reload).

Connect the MCP server to Claude Desktop
----------------------------------------

Add an entry to the `mcpServers` object of claude_desktop_config.json (replace the placeholder path):

    {
      "mcpServers": {
        "forja-todo-example": {
          "command": "C:\\path\\to\\ForjaTodoExample.exe",
          "args": ["--mcp"]
        }
      }
    }

Tools exposed: tasks_list (no arguments) and tasks_create (title: 1 to 120 bytes). Deleting and
toggling are NOT exposed to MCP; tasks.delete also refuses any origin other than "ui".
Task titles returned to the client are DATA; the server says so in its instructions.

Electron / Node.js to Forja
---------------------------

    Electron / Node.js                         Forja version (this example)
    -----------------------------------------  -----------------------------------------------
    main process (Node)                        the .exe itself (native code, one process)
    renderer process (Chromium)                WebView2 control (the Windows system runtime)
    ipcMain / ipcRenderer (channels)           one bridge: window.call(command, args) -> dispatch
    preload script + contextIsolation          CSP in the page + a single bridge function
    fs / sqlite3 (native node addon)           std:file + vendor:db (SQLite compiled in)
    electron-builder / installer               one .exe, roughly 2.7 MB (release, this app)
    node_modules                               nothing: Forja packages are compiled in
    async IPC handlers                         the command runs on the UI thread (local, in ms)

Limits (be honest about them)
-----------------------------

- Windows x64 only. The webview package is not built for Linux, wasm, Android or iOS.
- Needs the WebView2 Runtime (Windows 11 has it; older Windows may need the Evergreen runtime).
- The WebView2 DLL is extracted once to %LOCALAPPDATA%\ForjaTodoExample\bin and checked by SHA-256.
- webview_set_html has a practical limit of about 2 MB per page; this page is far smaller.
- Closing through the title bar button was not tested; the self-test closes the window by itself.
- Commands run on the UI thread, which is fine for local SQLite queries of a few milliseconds.
- Title length is counted in UTF-8 bytes (120 bytes), so accented text can hold fewer than 120 letters.

Security notes
--------------

- This example stores NO secret: there is no token, key, password or account in the code.
- A real app that needs a secret (API token, password) should ask for it in the UI and keep it
  encrypted with the Windows DPAPI, never in the source, in a plain file or in the page.
- The page has a Content-Security-Policy (default-src 'none'; scripts and styles inline only).
  Every text that comes from the database enters the page with textContent, never innerHTML.
- SQL always uses placeholders (?); no value is pasted into a statement.
- MCP is limited to an allowlist; the window is the only origin allowed to delete.

Version 0.1.0 (15/12/2026). Forja 0.50.0 or newer (build.py passes --icon app.ico).
