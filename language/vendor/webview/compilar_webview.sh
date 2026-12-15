#!/bin/sh
# Compila webview.dll (webview/webview master) com g++ estatico. Uso: sh compilar_webview.sh [std]
# Pasta de trabalho S (padrao: ./webview_build; troque com WEBVIEW_BUILD=<pasta>) com a estrutura:
#   S/fontes/webview/...                          clone do webview/webview (core/include, core/src, compatibility/mingw/include)
#   S/fontes/nuget_webview2/extraido/...          pacote NuGet Microsoft.Web.WebView2 extraido (so o cabecalho WebView2.h e usado)
#   S/out/                                        saida (webview.dll e libwebview.dll.a)
# Rode a partir de uma pasta neutra: o g++ grava o caminho do fonte na DLL (macros __FILE__ das mensagens de erro).
S="${WEBVIEW_BUILD:-./webview_build}"
STD="${1:-c++14}"
g++ -shared -static -O2 -std=$STD -DWEBVIEW_BUILD_SHARED \
  -I"$S/fontes/webview/core/include" \
  -I"$S/fontes/webview/compatibility/mingw/include" \
  -I"$S/fontes/nuget_webview2/extraido/build/native/include" \
  "$S/fontes/webview/core/src/webview.cc" \
  -o "$S/out/webview.dll" -Wl,--out-implib,"$S/out/libwebview.dll.a" \
  -lole32 -lshell32 -lshlwapi -luser32 -ladvapi32 -lversion
