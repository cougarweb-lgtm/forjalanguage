# test_mcp.py 0.1.1 - end-to-end test of `ForjaTodoExample.exe --mcp`: starts the program, sends JSON-RPC lines on stdin and checks each answer.
# Run: python test_mcp.py [caminho\ForjaTodoExample.exe]   (default: build\ForjaTodoExample.exe next to this file). Exit 0 = all checks passed.
# Depends on: nothing outside the standard library. The database is a temporary file, removed at the end.
# Changelog: 0.1.1 (15/12/2026) a relative exe path now works (made absolute). 0.1.0 (15/12/2026) creation.
import json
import os
import shutil
import subprocess
import sys
import tempfile

PastaDoScript = os.path.dirname(os.path.abspath(__file__))


def RodarServidor(Exe, Linhas, CaminhoBanco):
    Entrada = "\n".join(Linhas) + "\n"
    Processo = subprocess.run(
        [Exe, "--mcp", "--db", CaminhoBanco],
        input=Entrada.encode("utf-8"),
        capture_output=True,
        timeout=60,
    )
    Saida = Processo.stdout.decode("utf-8").splitlines()
    return Processo.returncode, [json.loads(Linha) for Linha in Saida if Linha.strip()]


def Conferir(Resultados, Nome, Condicao, Detalhe=""):
    Resultados.append((Nome, bool(Condicao), Detalhe))


def MontarPedidos():
    return [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}}),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "tasks_create", "arguments": {"title": "Buy milk"}}}),
        json.dumps({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "tasks_list", "arguments": {}}}),
        json.dumps({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "tasks_delete", "arguments": {"id": 1}}}),
        json.dumps({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "tasks_create", "arguments": {"title": ""}}}),
    ]


def ConferirRespostas(Respostas):
    Resultados = []
    Conferir(Resultados, "seis respostas (a notificacao nao tem)", len(Respostas) == 6, str(len(Respostas)))
    PorId = {Resposta.get("id"): Resposta for Resposta in Respostas}
    Initialize = PorId.get(1, {})
    Conferir(Resultados, "initialize: protocolVersion 2025-06-18", Initialize.get("result", {}).get("protocolVersion") == "2025-06-18")
    Conferir(Resultados, "initialize: nome do servidor", Initialize.get("result", {}).get("serverInfo", {}).get("name") == "forja-todo-example")
    Ferramentas = PorId.get(2, {}).get("result", {}).get("tools", [])
    Nomes = [Ferramenta.get("name") for Ferramenta in Ferramentas]
    Conferir(Resultados, "tools/list: exatamente 2 tools", len(Ferramentas) == 2, str(Nomes))
    Conferir(Resultados, "tools/list: tasks_list e tasks_create", Nomes == ["tasks_list", "tasks_create"], str(Nomes))
    Criar = PorId.get(3, {}).get("result", {})
    Conferir(Resultados, "tasks_create: isError false", Criar.get("isError") is False, json.dumps(Criar)[:200])
    Listar = PorId.get(4, {}).get("result", {})
    TextoLista = Listar.get("content", [{}])[0].get("text", "")
    Conferir(Resultados, "tasks_list: traz 'Buy milk' criada", "Buy milk" in TextoLista, TextoLista[:200])
    Apagar = PorId.get(5, {}).get("result", {})
    Conferir(Resultados, "tools/call tasks_delete: fora da lista branca (isError true)", Apagar.get("isError") is True)
    Vazio = PorId.get(6, {}).get("result", {})
    Conferir(Resultados, "tasks_create com titulo vazio: isError true", Vazio.get("isError") is True)
    return Resultados


def Principal():
    Exe = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(PastaDoScript, "build", "ForjaTodoExample.exe")
    PastaTemporaria = tempfile.mkdtemp(prefix="fj_prova_mcp_")
    try:
        CaminhoBanco = os.path.join(PastaTemporaria, "todo.db")
        Codigo, Respostas = RodarServidor(Exe, MontarPedidos(), CaminhoBanco)
        Resultados = ConferirRespostas(Respostas)
        Conferir(Resultados, "processo sai com 0 quando stdin fecha", Codigo == 0, str(Codigo))
    finally:
        shutil.rmtree(PastaTemporaria, ignore_errors=True)
    Falhas = [Item for Item in Resultados if not Item[1]]
    for Nome, Ok, Detalhe in Resultados:
        print(("ok   " if Ok else "FALHA ") + Nome + ("" if Ok else " -> " + Detalhe))
    print(f"{len(Resultados) - len(Falhas)} verificacoes, {len(Falhas)} falharam")
    return 1 if Falhas else 0


if __name__ == "__main__":
    sys.exit(Principal())
