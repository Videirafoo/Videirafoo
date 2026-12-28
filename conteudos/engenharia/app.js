"use strict";
const $ = id => document.getElementById(id);
function status(message, error = false) {
  $("status").textContent = message;
  $("status").classList.toggle("error", error);
}
function row(values) {
  const tr = document.createElement("tr");
  for (const value of values) {
    const td = document.createElement("td");
    td.textContent = String(value);
    tr.append(td);
  }
  return tr;
}
function options(select, values, emptyText) {
  const selected = select.value;
  select.replaceChildren();
  if (!values.length) {
    const option = new Option(emptyText, "");
    select.add(option);
    select.closest("form").querySelector("button").disabled = true;
  } else {
    for (const [code, label] of values) select.add(new Option(label, code));
    if (values.some(([code]) => code === selected)) select.value = selected;
    select.closest("form").querySelector("button").disabled = false;
  }
}
async function request(path, body) {
  const response = await fetch(path, body === undefined ? {} : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.erro || "Falha na requisição");
  return data;
}
async function refresh() {
  const data = await request("/api/estado");
  $("total").textContent = data.itens.length;
  $("available").textContent = data.itens.filter(i => i.disponivel).length;
  $("active").textContent = data.emprestimos.length;
  $("items").replaceChildren(...data.itens.map(i => row([i.codigo, i.titulo,
    i.tipo === "livro" ? "Livro" : "Ebook", i.disponivel ? "Disponível" : "Emprestado"])));
  $("loans").replaceChildren(...data.emprestimos.map(e => row([e.codigo,e.leitor,e.inicio,e.vencimento])));
  options($("borrowCode"), data.itens.filter(i => i.disponivel).map(i => [i.codigo, i.codigo + " — " + i.titulo]), "Nenhum item disponível");
  options($("returnCode"), data.emprestimos.map(e => [e.codigo,e.codigo + " — " + e.leitor]), "Nenhum empréstimo ativo");
}
let busy = false;
function wire(id, path, message) {
  const form = $(id);
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (busy) return;
    busy = true;
    const button = form.querySelector("button");
    button.disabled = true;
    try {
      await request(path, Object.fromEntries(new FormData(form)));
      if (id === "register") form.reset();
      if (id === "borrow") $("reader").value = "";
      await refresh();
      status(message);
    } catch (error) {
      status(error.message, true);
      try { await refresh(); } catch { /* Mantém a mensagem original. */ }
    } finally {
      busy = false;
      if (id === "register") button.disabled = false;
      else button.disabled = !form.querySelector("select").value;
    }
  });
}
const now = new Date();
$("start").value = [now.getFullYear(), String(now.getMonth()+1).padStart(2,"0"), String(now.getDate()).padStart(2,"0")].join("-");
wire("register","/api/itens","Item cadastrado.");
wire("borrow","/api/emprestimos","Empréstimo registrado.");
wire("return","/api/devolucoes","Devolução registrada.");
refresh().then(() => status("Catálogo atualizado.")).catch(error => status(error.message,true));
