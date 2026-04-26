const $ = (sel) => document.querySelector(sel);

async function refreshPosList() {
  const r = await fetch("/api/pos_list").then((x) => x.json());
  const sel = $("#posFilter");
  const cur = sel.value;
  sel.innerHTML = '<option value="">all POS</option>' +
    r.pos.map((p) => `<option value="${p}">${p}</option>`).join("");
  sel.value = cur;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[c]);
}

let editModal;

async function refresh() {
  const params = new URLSearchParams({
    q: $("#searchQ").value,
    pos: $("#posFilter").value,
    min_freq: $("#minFreq").value,
    has_collocations: $("#hasCol").checked ? "true" : "false",
  });
  const data = await fetch("/api/lexicon?" + params).then((x) => x.json());
  $("#counter").textContent = data.total + " entries";
  const rows = data.items.map((r) => {
    const forms = Object.entries(r.forms || {})
      .map(([k, v]) => `${escapeHtml(k)}<sup>${v}</sup>`).join(", ");
    const cols = (r.collocations || [])
      .map((c) => `<span class="collocation-pill">${escapeHtml(c)}</span>`).join(" ");
    return `<tr>
      <td class="lemma-cell">${escapeHtml(r.lemma)}</td>
      <td><span class="badge bg-light text-dark">${escapeHtml(r.pos)}</span></td>
      <td>${r.frequency}</td>
      <td><span class="small text-muted">${forms}</span></td>
      <td>${cols || '<span class="text-muted small">—</span>'}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-link p-0 me-2 edit-btn"
                data-lemma="${escapeHtml(r.lemma)}"
                data-pos="${escapeHtml(r.pos)}"
                data-col='${escapeHtml((r.collocations || []).join("; "))}'>
          <i class="bi bi-pencil"></i></button>
        <button class="btn btn-sm btn-link text-danger p-0 del-btn"
                data-lemma="${escapeHtml(r.lemma)}">
          <i class="bi bi-trash"></i></button>
      </td>
    </tr>`;
  }).join("");
  $("#lexBody").innerHTML = rows;

  document.querySelectorAll(".edit-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("#ed_lemma").value = btn.dataset.lemma;
      $("#ed_pos").value = btn.dataset.pos;
      $("#ed_col").value = btn.dataset.col;
      $("#ed_lemma").readOnly = true;
      editModal.show();
    });
  });
  document.querySelectorAll(".del-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (!confirm("Delete '" + btn.dataset.lemma + "'?")) return;
      await fetch("/api/entry/" + encodeURIComponent(btn.dataset.lemma), { method: "DELETE" });
      refresh();
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  editModal = new bootstrap.Modal($("#editModal"));
  $("#uploadForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = $("#fileInput").files[0];
    if (!f) return;
    $("#uploadStatus").textContent = "Processing " + f.name + "...";
    const fd = new FormData();
    fd.append("file", f);
    const r = await fetch("/upload", { method: "POST", body: fd });
    if (!r.ok) { $("#uploadStatus").textContent = "Error"; return; }
    const j = await r.json();
    $("#uploadStatus").innerHTML =
      `Done in <strong>${j.stats.ms_total} ms</strong>. ${j.size} lexemes.`;
    await refreshPosList();
    refresh();
  });
  $("#searchQ").addEventListener("input", refresh);
  $("#posFilter").addEventListener("change", refresh);
  $("#minFreq").addEventListener("input", () => {
    $("#freqVal").textContent = $("#minFreq").value;
    refresh();
  });
  $("#hasCol").addEventListener("change", refresh);

  $("#saveBtn").addEventListener("click", async () => {
    const name = $("#saveName").value.trim();
    if (!name) return alert("Enter a dictionary name");
    const fd = new FormData(); fd.append("name", name);
    const r = await fetch("/api/save", { method: "POST", body: fd });
    if (r.ok) {
      const j = await r.json();
      alert("Saved: " + j.path);
      const sel = $("#loadName");
      sel.innerHTML = '<option value="">— select —</option>' +
        j.saved.map((n) => `<option value="${n}">${n}</option>`).join("");
    } else { alert("Save failed"); }
  });

  $("#loadBtn").addEventListener("click", async () => {
    const name = $("#loadName").value;
    if (!name) return;
    const fd = new FormData(); fd.append("name", name);
    await fetch("/api/load", { method: "POST", body: fd });
    await refreshPosList();
    refresh();
  });

  $("#ed_save").addEventListener("click", async () => {
    const fd = new FormData();
    fd.append("lemma", $("#ed_lemma").value);
    fd.append("pos", $("#ed_pos").value);
    fd.append("collocations", $("#ed_col").value);
    await fetch("/api/entry", { method: "POST", body: fd });
    editModal.hide();
    refresh();
  });

  refreshPosList(); refresh();
});
