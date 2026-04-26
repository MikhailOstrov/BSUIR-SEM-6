const $ = (s) => document.querySelector(s);
const escape = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

function renderAnalysis(a) {
  $("#curSent").textContent = `Sentence #${a.index + 1}`;
  $("#curStat").textContent = `${a.entities.length} ents · ${a.roles.length} roles · ${Object.keys(a.senses || {}).length} synsets`;
  $("#depSvg").innerHTML = a.svg || '<div class="text-muted small">No SVG available</div>';

  if (!a.entities.length) {
    $("#nerBody").innerHTML = '<div class="text-muted small">No named entities found.</div>';
  } else {
    $("#nerBody").innerHTML = a.entities.map((e) =>
      `<span class="entity-badge"><strong>${escape(e.text)}</strong> · ${escape(e.label)}</span>`
    ).join("");
  }

  if (!a.roles.length) {
    $("#rolesBody").innerHTML = '<div class="text-muted small">No semantic roles extracted.</div>';
  } else {
    const grouped = {};
    a.roles.forEach((r) => {
      grouped[r.head] = grouped[r.head] || [];
      grouped[r.head].push(r);
    });
    $("#rolesBody").innerHTML = Object.entries(grouped).map(([verb, items]) => `
      <div class="mb-3">
        <strong class="text-success">VERB: ${escape(verb)}</strong>
        ${items.map((r) => `
          <div class="role-row">
            <span class="badge bg-success">${escape(r.role)}</span>
            <span class="ms-2">${escape(r.text)}</span>
            <span class="text-muted small">(dep=${escape(r.dep)})</span>
          </div>
        `).join("")}
      </div>
    `).join("");
  }

  const senses = a.senses || {};
  const keys = Object.keys(senses);
  if (!keys.length) {
    $("#wnBody").innerHTML = '<div class="text-muted small">No WordNet senses found.</div>';
  } else {
    $("#wnBody").innerHTML = keys.map((k) => `
      <div class="mb-3">
        <strong>${escape(k)}</strong>
        ${senses[k].map((s) => `
          <div class="sense-card">
            <div><strong>${escape(s.name)}</strong> — <em>${escape(s.definition)}</em></div>
            ${s.examples && s.examples.length ? '<div class="small text-muted">Examples: ' + s.examples.map(escape).join("; ") + '</div>' : ""}
            ${s.hypernyms && s.hypernyms.length ? '<div class="small">Hypernyms: ' + s.hypernyms.map(escape).join(", ") + '</div>' : ""}
            ${s.hyponyms && s.hyponyms.length ? '<div class="small">Hyponyms: ' + s.hyponyms.map(escape).join(", ") + '</div>' : ""}
          </div>
        `).join("")}
      </div>
    `).join("");
  }
}

async function loadSentence(idx) {
  const a = await fetch("/api/sentence/" + idx).then((r) => r.json());
  renderAnalysis(a);
  document.querySelectorAll(".sent-item").forEach((el) =>
    el.classList.toggle("active", parseInt(el.dataset.idx) === idx));
}

async function refreshList() {
  const r = await fetch("/api/sentences").then((x) => x.json());
  $("#sentList").innerHTML = r.items.map((it) => `
    <li class="list-group-item sent-item small" data-idx="${it.index}">
      <strong>#${it.index + 1}</strong>
      <span class="text-muted">(${it.entities} ents · ${it.roles} roles)</span><br/>
      ${escape(it.text.slice(0, 80))}${it.text.length > 80 ? "…" : ""}
    </li>
  `).join("") || '<li class="list-group-item small text-muted">no sentences yet</li>';
  document.querySelectorAll(".sent-item").forEach((el) =>
    el.addEventListener("click", () => loadSentence(parseInt(el.dataset.idx))));
  if (r.items.length) loadSentence(0);
  if (r.summary && r.summary.ms_total !== undefined) {
    $("#status").innerHTML =
      `Done in <strong>${r.summary.ms_total} ms</strong> · ${r.summary.sentence_count} sentences · ${r.summary.entity_count} entities · ${r.summary.role_count} roles`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  $("#uploadForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    $("#status").textContent = "Analysing...";
    const r = await fetch("/upload", { method: "POST", body: fd });
    if (r.ok) refreshList();
    else $("#status").textContent = "Error";
  });
  $("#adhocForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = $("#adhocText").value.trim();
    if (!text) return;
    const fd = new FormData(); fd.append("text", text);
    const a = await fetch("/api/analyse_sentence", { method: "POST", body: fd }).then((r) => r.json());
    renderAnalysis(a);
    $("#sentList").innerHTML =
      `<li class="list-group-item sent-item active small" data-idx="0"><strong>ad hoc</strong><br/>${escape(text.slice(0, 80))}</li>`;
  });
  $("#saveBtn").addEventListener("click", async () => {
    const name = $("#saveName").value.trim();
    if (!name) return alert("Enter a name");
    const fd = new FormData(); fd.append("name", name);
    const r = await fetch("/api/save", { method: "POST", body: fd });
    if (r.ok) alert("Saved");
    else alert("Save failed");
  });
  refreshList();
});
