const API_BASE = "http://localhost:8000";

const $ = (id) => document.getElementById(id);
const btn = $("analyzeBtn");
const statusEl = $("status");
const errorEl = $("error");
const result = $("result");

btn.addEventListener("click", async () => {
  errorEl.classList.add("hidden");
  result.classList.add("hidden");
  statusEl.textContent = "Analizando…";

  const text = $("text").value.trim();
  if (!text) {
    statusEl.textContent = "";
    return showError("El texto es requerido.");
  }
  if (text.length > 3000) {
    statusEl.textContent = "";
    return showError("El texto supera el límite (3000 caracteres).");
  }

  try {
    const resp = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Ocurrió un error");

    $("sentiment").textContent = data.sentiment || "—";
    $("confidence").textContent = (data.confidence ?? 0).toFixed(4);

    result.classList.remove("hidden");
    statusEl.textContent = "Listo ✅";
  } catch (e) {
    statusEl.textContent = "";
    showError(e.message);
  }
});

function showError(msg) {
  errorEl.textContent = msg;
  errorEl.classList.remove("hidden");
}
