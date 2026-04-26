const $ = (s) => document.querySelector(s);
const escape = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let docModal;

async function loadSummary() {
  const s = await fetch("/api/summary").then((r) => r.json());
  $("#cstats").textContent =
    `docs: ${s.doc_count} · words: ${s.total_words} · sentences: ${s.total_sentences}`;
  const list = s.documents.map((d) => `
    <li class="list-group-item doc-item d-flex justify-content-between align-items-start" data-id="${escape(d.doc_id)}">
      <div>
        <div><strong>${escape(d.title)}</strong></div>
        <div class="small text-muted">${escape(d.doc_id)} · ${d.word_count} words</div>
      </div>
      <button class="btn btn-sm btn-link text-danger del-doc" data-id="${escape(d.doc_id)}"><i class="bi bi-trash"></i></button>
    </li>
  `).join("");
  $("#docList").innerHTML = list;

  const opts = '<option value="">' + (s.documents.length ? "all documents" : "no documents") + "</option>" +
    s.documents.map((d) => `<option value="${escape(d.doc_id)}">${escape(d.title)}</option>`).join("");
  $("#docFilter").innerHTML = opts;
  $("#freqDoc").innerHTML = '<option value="">whole corpus</option>' +
    s.documents.map((d) => `<option value="${escape(d.doc_id)}">${escape(d.title)}</option>`).join("");

  document.querySelectorAll(".doc-item").forEach((el) => {
    el.addEventListener("click", (ev) => {
      if (ev.target.closest(".del-doc")) return;
      openDoc(el.dataset.id);
    });
  });
  document.querySelectorAll(".del-doc").forEach((b) => {
    b.addEventListener("click", async (ev) => {
      ev.stopPropagation();
      if (!confirm("Delete '" + b.dataset.id + "'?")) return;
      await fetch("/api/document/" + encodeURIComponent(b.dataset.id), { method: "DELETE" });
      loadSummary();
    });
  });
}

async function openDoc(id) {
  const d = await fetch("/api/document/" + encodeURIComponent(id)).then((r) => r.json());
  $("#docTitle").textContent = d.title;
  $("#docText").textContent = d.text;
  $("#metaDocId").value = id;
  $("#metaTitle").value = d.title;
  $("#metaDomain").value = d.meta.domain || "";
  $("#metaLanguage").value = d.meta.language || "";
  $("#metaAuthor").value = d.meta.author || "";
  docModal.show();
}

async function search() {
  const q = $("#queryInput").value.trim();
  if (!q) return;
  const docId = $("#docFilter").value;

  const lex = await fetch("/api/lexeme?q=" + encodeURIComponent(q)).then((r) => r.json());
  $("#lexCard").style.display = "block";
  const formsHtml = Object.entries(lex.forms || {})
    .map(([k, v]) => `${escape(k)}<sup>${v}</sup>`).join(", ");
  const perDocHtml = Object.entries(lex.per_document || {})
    .map(([k, v]) => `<span class="badge bg-light text-dark border me-1">${escape(k)}: ${v}</span>`).join(" ");
  $("#lexBody").innerHTML = `
    <div><strong>Lemma:</strong> ${escape(lex.lemma)} &nbsp;
         <strong>POS:</strong> ${escape((lex.pos || []).join(", "))}</div>
    <div><strong>Total occurrences:</strong> ${lex.total_freq}
         &nbsp; <strong>Document frequency:</strong> ${lex.doc_freq}</div>
    <div class="mt-1"><strong>Forms:</strong> ${formsHtml || "—"}</div>
    <div class="mt-1"><strong>Per document:</strong> ${perDocHtml || "—"}</div>
  `;

  const params = new URLSearchParams({ q });
  if (docId) params.append("doc_id", docId);
  const data = await fetch("/api/kwic?" + params).then((r) => r.json());
  $("#kwicCard").style.display = "block";
  $("#kwicBody").innerHTML = data.items.map((i) => `
    <tr>
      <td class="small text-muted">${escape(i.title)}</td>
      <td class="kwic-left">${escape(i.left)}</td>
      <td class="kwic-match">${escape(i.match)}</td>
      <td class="kwic-right">${escape(i.right)}</td>
    </tr>
  `).join("") || `<tr><td colspan="4" class="text-center small text-muted py-3">No matches</td></tr>`;
}

async function frequency() {
  const params = new URLSearchParams({ top: "60" });
  const d = $("#freqDoc").value;
  const p = $("#freqPos").value;
  if (d) params.append("doc_id", d);
  if (p) params.append("pos", p);
  const r = await fetch("/api/frequency?" + params).then((x) => x.json());
  $("#freqBody").innerHTML = r.items.map((it, i) => `
    <tr><td>${i+1}</td><td>${escape(it.lemma)}</td>
        <td><span class="badge bg-light text-dark border">${escape(it.pos)}</span></td>
        <td class="text-end">${it.freq}</td></tr>
  `).join("") || `<tr><td colspan="4" class="text-center small text-muted py-3">empty</td></tr>`;
}

document.addEventListener("DOMContentLoaded", () => {
  docModal = new bootstrap.Modal($("#docModal"));
  loadSummary();
  $("#rebuildBtn").addEventListener("click", async () => {
    $("#rebuildBtn").disabled = true;
    await fetch("/api/rebuild", { method: "POST" });
    await loadSummary();
    $("#rebuildBtn").disabled = false;
  });
  $("#uploadForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const r = await fetch("/api/document", { method: "POST", body: fd });
    if (r.ok) { e.target.reset(); loadSummary(); }
  });
  $("#searchBtn").addEventListener("click", search);
  $("#queryInput").addEventListener("keydown", (e) => { if (e.key === "Enter") search(); });
  $("#freqBtn").addEventListener("click", frequency);
  $("#metaForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("#metaDocId").value;
    const fd = new FormData();
    fd.append("title", $("#metaTitle").value);
    fd.append("domain", $("#metaDomain").value);
    fd.append("language", $("#metaLanguage").value);
    fd.append("author", $("#metaAuthor").value);
    await fetch("/api/document/" + encodeURIComponent(id) + "/meta", { method: "POST", body: fd });
    docModal.hide();
    loadSummary();
  });
  frequency();
});
