"use strict";
const Algorithms = (() => {
  function trace(values, target, mode) {
    if (!Array.isArray(values) || values.length < 1 || values.length > 40 ||
        !values.every(Number.isSafeInteger) || !Number.isSafeInteger(target) ||
        !["linear", "binary", "bubble"].includes(mode)) throw new Error("Use 1 a 40 números inteiros.");
    const a = [...values], steps = [];
    let comparisons = 0, swaps = 0, found = -1;
    const record = (indices, message) => steps.push({values: [...a], indices, message, comparisons, swaps});
    if (mode === "binary") a.sort((x, y) => x - y);
    record([], mode === "binary" ? "Lista ordenada: pré-requisito da busca binária." : "Estado inicial.");
    if (mode === "linear") {
      for (let i = 0; i < a.length; i++) {
        comparisons++; record([i], "Comparar o alvo com a posição " + i);
        if (a[i] === target) { found = i; break; }
      }
    } else if (mode === "binary") {
      let lo = 0, hi = a.length - 1;
      while (lo <= hi) {
        const mid = Math.floor((lo + hi) / 2);
        comparisons++; record([lo, mid, hi], "Intervalo " + lo + "–" + hi + "; meio " + mid);
        if (a[mid] === target) { found = mid; break; }
        if (a[mid] < target) lo = mid + 1; else hi = mid - 1;
      }
    } else {
      for (let end = a.length - 1; end > 0; end--) {
        let changed = false;
        for (let j = 0; j < end; j++) {
          comparisons++; const swap = a[j] > a[j + 1];
          if (swap) { [a[j], a[j+1]] = [a[j+1], a[j]]; swaps++; changed = true; }
          record([j,j+1], swap ? "Trocar vizinhos fora de ordem." : "Vizinhos em ordem.");
        }
        if (!changed) break;
      }
    }
    record(found === -1 ? [] : [found], mode === "bubble" ? "Ordenação concluída." : found < 0 ? "Alvo ausente." : "Alvo encontrado no índice " + found + ".");
    return {steps, comparisons, swaps, found, values: a};
  }
  const challenges = [
    {title:"1 · Busca linear", mode:"linear", values:[3,1,8,5], target:8},
    {title:"2 · Busca binária", mode:"binary", values:[2,4,6,8,10,12,14], target:14},
    {title:"3 · Ordenação", mode:"bubble", values:[4,3,2,1], target:0}
  ];
  return {trace, challenges};
})();
if (typeof module !== "undefined") module.exports = Algorithms;
if (typeof document !== "undefined") {
  const $ = id => document.getElementById(id);
  let result, index = 0, challenge = 0;
  function render() {
    const step = result.steps[index];
    $("cells").replaceChildren(...step.values.map((value, i) => {
      const cell = document.createElement("span");
      cell.className = "cell" + (step.indices.includes(i) ? " active" : "");
      cell.textContent = value; cell.setAttribute("aria-label", "Índice " + i + ", valor " + value);
      return cell;
    }));
    $("status").textContent = (index+1) + "/" + result.steps.length + " · " + step.message +
      " · Comparações: " + step.comparisons + " · Trocas: " + step.swaps;
    $("prev").disabled = index === 0; $("next").disabled = index === result.steps.length - 1;
  }
  function run() {
    try {
      const raw = $("values").value.split(",").map(x => x.trim());
      if (!raw.every(x => /^-?\d+$/.test(x)) || !/^-?\d+$/.test($("target").value.trim())) throw new Error("Informe inteiros separados por vírgula e um alvo inteiro.");
      const values = raw.map(Number), target = Number($("target").value), mode = $("mode").value;
      result = Algorithms.trace(values, target, mode); index = 0; render();
      const line = Algorithms.trace(values, target, "linear"), binary = Algorithms.trace(values, target, "binary");
      $("comparison").textContent = "Busca linear: " + line.comparisons + " comparações. Binária: " + binary.comparisons +
        " comparações após ordenar (custo da ordenação não incluído).";
      $("error").textContent = "";
    } catch (error) { $("error").textContent = error.message; }
  }
  function showChallenge() {
    const c = Algorithms.challenges[challenge];
    $("challenge").textContent = c.title + " · Valores: " + c.values.join(", ") +
      (c.mode === "bubble" ? "" : " · Alvo: " + c.target) + ". Quantas comparações serão feitas?";
    $("answer").value = ""; $("feedback").textContent = "";
    $("advance").disabled = true;
  }
  $("run").addEventListener("click", run);
  $("prev").addEventListener("click", () => { if (index > 0) { index--; render(); } });
  $("next").addEventListener("click", () => { if (index < result.steps.length-1) { index++; render(); } });
  $("check").addEventListener("click", () => {
    const c = Algorithms.challenges[challenge];
    const expected = Algorithms.trace(c.values,c.target,c.mode).comparisons;
    if ($("answer").value.trim() !== "" && Number($("answer").value) === expected) {
      $("feedback").textContent = challenge === Algorithms.challenges.length - 1 ? "Correto! Todos os desafios concluídos." : "Correto! Avance para o próximo.";
      $("advance").disabled = challenge === Algorithms.challenges.length - 1;
    } else { $("feedback").textContent = "Revise os passos. Conte cada comparação de valores."; }
  });
  $("advance").addEventListener("click", () => { if (challenge < Algorithms.challenges.length-1) { challenge++; showChallenge(); } });
  $("restart").addEventListener("click", () => { challenge = 0; showChallenge(); });
  showChallenge(); run();
}
