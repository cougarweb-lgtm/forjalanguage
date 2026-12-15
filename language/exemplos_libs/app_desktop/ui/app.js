// app.js 0.1.0 - page logic: draws the list and sends each action through enviar(command, args), which calls window.call (bound by the .exe).
// Outside the window (opening index.html in a plain browser) enviar uses an in-memory stand-in with the same envelope contract.
// Every text from the database goes in through textContent, never innerHTML.
// Changelog: 0.1.0 (15/12/2026) creation.
"use strict";

const estado = { tarefas: [] };

const simulado = (function () {
  let proximo = 1;
  const tarefas = [];
  const sucesso = (dados) => ({ ok: true, data: dados });
  const falha = (code, message) => ({ ok: false, error: { code, message } });

  function tituloValido(titulo) {
    if (typeof titulo !== "string") return false;
    const bytes = new TextEncoder().encode(titulo).length;
    if (bytes === 0 || bytes > 120) return false;
    if (/[\x00-\x1f\x7f]/.test(titulo)) return false;
    return titulo.trim().length > 0;
  }

  return function (comando, args) {
    if (comando === "app.state") {
      return sucesso({ app: "Forja Todo Example", version: "0.1.0", origin: "ui", schema: 1 });
    }
    if (comando === "tasks.list") {
      return sucesso({ tasks: tarefas.map((t) => ({ ...t })) });
    }
    if (comando === "tasks.create") {
      if (!tituloValido(args.title)) return falha("bad_args", "Invalid arguments for this command.");
      const tarefa = { id: proximo++, title: args.title, done: false, created_at: new Date().toISOString() };
      tarefas.push(tarefa);
      return sucesso({ id: tarefa.id });
    }
    if (comando === "tasks.toggle" || comando === "tasks.delete") {
      const indice = tarefas.findIndex((t) => t.id === args.id);
      if (indice < 0) return falha("not_found", "Task not found.");
      if (comando === "tasks.toggle") tarefas[indice].done = !tarefas[indice].done;
      else tarefas.splice(indice, 1);
      return sucesso({ id: args.id });
    }
    return falha("unknown_command", "Unknown command.");
  };
})();

// Sends one command: the .exe binds window.call; in a plain browser the stand-in answers. Always resolves to the envelope.
async function enviar(comando, args = {}) {
  if (typeof window.call === "function") {
    return window.call(comando, args);
  }
  return simulado(comando, args);
}

function mostrarErro(mensagem) {
  const aviso = document.getElementById("aviso");
  aviso.textContent = mensagem;
  aviso.classList.toggle("d-none", !mensagem);
}

function atualizarResumo() {
  const total = estado.tarefas.length;
  const feitas = estado.tarefas.filter((t) => t.done).length;
  document.getElementById("feitas").textContent = String(feitas);
  document.getElementById("pendentes").textContent = String(total - feitas);
  const percentual = total === 0 ? 0 : Math.round((feitas * 100) / total);
  document.getElementById("progresso").style.width = percentual + "%";
  document.getElementById("vazio").classList.toggle("d-none", total > 0);
}

function desenharLista() {
  const lista = document.getElementById("lista");
  lista.replaceChildren();
  for (const tarefa of estado.tarefas) {
    const item = document.createElement("li");
    item.className = "list-group-item d-flex align-items-center gap-2";

    const marca = document.createElement("input");
    marca.type = "checkbox";
    marca.className = "form-check-input mt-0";
    marca.checked = tarefa.done;
    marca.setAttribute("aria-label", "Done");
    marca.addEventListener("change", () => executar("tasks.toggle", { id: tarefa.id }));

    const texto = document.createElement("span");
    texto.className = "flex-grow-1 tarefa-texto" + (tarefa.done ? " tarefa-feita" : "");
    texto.textContent = tarefa.title;

    const apagar = document.createElement("button");
    apagar.type = "button";
    apagar.className = "btn btn-outline-danger btn-sm";
    apagar.textContent = "Delete";
    apagar.addEventListener("click", () => executar("tasks.delete", { id: tarefa.id }));

    item.append(marca, texto, apagar);
    lista.append(item);
  }
  atualizarResumo();
}

async function carregar() {
  const envelope = await enviar("tasks.list", {});
  if (!envelope.ok) {
    mostrarErro(envelope.error.message);
    return;
  }
  estado.tarefas = envelope.data.tasks;
  desenharLista();
}

// Runs an action; on success reloads the list, on failure shows the message from the envelope.
async function executar(comando, args) {
  const envelope = await enviar(comando, args);
  if (!envelope.ok) {
    mostrarErro(envelope.error.message);
    return false;
  }
  mostrarErro("");
  await carregar();
  return true;
}

function alternarTema() {
  const html = document.documentElement;
  const escuro = html.getAttribute("data-bs-theme") !== "dark";
  html.setAttribute("data-bs-theme", escuro ? "dark" : "light");
  document.getElementById("tema").textContent = escuro ? "Light" : "Dark";
}

document.getElementById("novo").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const campo = document.getElementById("titulo");
  const criada = await executar("tasks.create", { title: campo.value });
  if (criada) campo.value = "";
  campo.focus();
});

document.getElementById("tema").addEventListener("click", alternarTema);

carregar();
