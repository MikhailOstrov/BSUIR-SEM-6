const $ = (s) => document.querySelector(s);
const escape = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

let currentSentences = [];

function renderSentence(p) {
  $("#curIdx").textContent = `sentence #${p.index + 1}`;
  $("#sentText").textContent = p.text;
  $("#depSvg").innerHTML = p.svg || '<div class="text-muted small">No SVG available</div>';
  $("#tokBody").innerHTML = p.tokens.map((t) => `
    <tr>
      <td>${t.idx}</td>
      <td><strong>${escape(t.text)}</strong></td>
      <td>${escape(t.lemma)}</td>
      <td><span class="badge bg-light text-dark border">${escape(t.pos)}</span></td>
      <td>${escape(t.tag)}</td>
      <td><span class="badge bg-light text-dark border">${escape(t.dep)}</span></td>
      <td>${escape(t.head_text)} (${t.head_idx})</td>
      <td class="small text-muted">${(t.children || []).join(",")}</td>
    </tr>
  `).join("");
}

async function loadSentence(idx) {
  const p = await fetch("/api/sentence/" + idx).then((r) => r.json());
  renderSentence(p);
  document.querySelectorAll(".sent-item").forEach((el) =>
    el.classList.toggle("active", parseInt(el.dataset.idx) === idx));
}

async function refreshList() {
  const r = await fetch("/api/sentences").then((x) => x.json());
  currentSentences = r.items;
  $("#sentList").innerHTML = r.items.map((it) => `
    <li class="list-group-item sent-item small" data-idx="${it.index}">
      <strong>#${it.index + 1}</strong>
      <span class="text-muted">(${it.tokens} tokens)</span><br/>
      ${escape(it.text.slice(0, 80))}${it.text.length > 80 ? "…" : ""}
    </li>
  `).join("") || '<li class="list-group-item small text-muted">no sentences yet</li>';
  document.querySelectorAll(".sent-item").forEach((el) => {
    el.addEventListener("click", () => loadSentence(parseInt(el.dataset.idx)));
  });
  if (r.items.length) loadSentence(0);
  if (r.summary && r.summary.ms_total !== undefined) {
    $("#parseStatus").innerHTML =
      `Parsed in <strong>${r.summary.ms_total} ms</strong> · ${r.summary.sentence_count} sentences · ${r.summary.token_count} tokens`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  $("#uploadForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    $("#parseStatus").textContent = "Parsing...";
    const r = await fetch("/upload", { method: "POST", body: fd });
    if (r.ok) refreshList();
    else $("#parseStatus").textContent = "Error";
  });
  $("#adhocForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = $("#adhocText").value.trim();
    if (!text) return;
    const fd = new FormData();
    fd.append("text", text);
    const p = await fetch("/api/parse_sentence", { method: "POST", body: fd }).then((r) => r.json());
    renderSentence(p);
    $("#sentList").innerHTML = `<li class="list-group-item sent-item active small" data-idx="0"><strong>ad hoc</strong><br/>${escape(text.slice(0, 80))}</li>`;
  });
  $("#saveBtn").addEventListener("click", async () => {
    const name = $("#saveName").value.trim();
    if (!name) return alert("Enter a name");
    const fd = new FormData(); fd.append("name", name);
    const r = await fetch("/api/save", { method: "POST", body: fd });
    if (r.ok) location.reload();
    else alert("Save failed");
  });
  $("#loadBtn").addEventListener("click", async () => {
    const name = $("#loadName").value;
    if (!name) return;
    const fd = new FormData(); fd.append("name", name);
    await fetch("/api/load", { method: "POST", body: fd });
    refreshList();
  });
  refreshList();
});
