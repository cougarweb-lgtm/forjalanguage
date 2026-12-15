// selftest.js 0.1.0 - page self-test, included only by --selftest: runs the commands through enviar(), checks each answer and sends the report to the .exe with window.finish(report).
// The .exe writes the report and exits 0 when failed = 0, 1 otherwise. Run: app.exe --selftest out.json --db tmp.db
// Changelog: 0.1.0 (15/12/2026) creation.
"use strict";

async function rodarAutoteste() {
  const checks = [];
  const conferir = (nome, condicao, detalhe = "") => {
    checks.push({ name: nome, ok: Boolean(condicao), detail: detalhe });
  };
  const achar = (lista, id) => lista.data.tasks.find((t) => t.id === id);

  try {
    const app = await enviar("app.state", {});
    conferir("app.state responde ok", app.ok === true);
    conferir("schema 1 gravado pela migracao", app.ok && app.data.schema === 1);

    const leite = await enviar("tasks.create", { title: "Buy milk" });
    conferir("criar 'Buy milk'", leite.ok === true, JSON.stringify(leite));
    const idLeite = leite.ok ? leite.data.id : -1;

    const vazia = await enviar("tasks.create", { title: "   " });
    conferir("titulo so com espacos e recusado", vazia.ok === false && vazia.error.code === "bad_args");

    const longo = await enviar("tasks.create", { title: "a".repeat(121) });
    conferir("titulo de 121 bytes e recusado", longo.ok === false && longo.error.code === "bad_args");

    const controle = await enviar("tasks.create", { title: "a\tb" });
    conferir("caractere de controle e recusado", controle.ok === false && controle.error.code === "bad_args");

    // lint-ok: js-dialogo-nativo texto de teste (payload de XSS guardado como texto, nunca executado)
    const marcacao = "<img src=x onerror=alert(1)>";
    const html = await enviar("tasks.create", { title: marcacao });
    conferir("marcacao HTML e gravada como texto", html.ok === true);
    const idHtml = html.ok ? html.data.id : -1;

    let lista = await enviar("tasks.list", {});
    const leiteNaLista = achar(lista, idLeite);
    conferir("listar traz 'Buy milk' pendente", leiteNaLista !== undefined && leiteNaLista.title === "Buy milk" && leiteNaLista.done === false);
    const htmlNaLista = achar(lista, idHtml);
    conferir("marcacao volta como texto puro", htmlNaLista !== undefined && htmlNaLista.title === marcacao);

    const alternada = await enviar("tasks.toggle", { id: idLeite });
    conferir("alternar marca como feita", alternada.ok === true);
    lista = await enviar("tasks.list", {});
    conferir("listar mostra a tarefa feita", achar(lista, idLeite).done === true);

    const inexistente = await enviar("tasks.toggle", { id: 999999 });
    conferir("alternar id inexistente = not_found", inexistente.ok === false && inexistente.error.code === "not_found");

    const apagada = await enviar("tasks.delete", { id: idLeite });
    conferir("apagar pela janela funciona", apagada.ok === true);
    lista = await enviar("tasks.list", {});
    conferir("tarefa apagada sai da lista", achar(lista, idLeite) === undefined);

    await enviar("tasks.delete", { id: idHtml });
  } catch (falha) {
    conferir("autoteste roda sem excecao", false, String(falha));
  }

  const falhas = checks.filter((c) => !c.ok).length;
  await window.finish({ passed: checks.length - falhas, failed: falhas, checks: checks });
}

rodarAutoteste();
