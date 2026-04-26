const $ = (s) => document.querySelector(s);
const escape = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

function appendMsg(turn) {
  const div = document.createElement("div");
  div.className = "msg " + (turn.role === "user" ? "user" : "system");
  const intentLine = turn.intent ? ` · intent: <code>${escape(turn.intent)}</code>` : "";
  div.innerHTML = `
    <div class="bubble">${escape(turn.text)}</div>
    <div class="meta small text-muted">${escape(turn.timestamp || "")}${intentLine}</div>
  `;
  $("#chatBody").appendChild(div);
  $("#chatBody").scrollTop = $("#chatBody").scrollHeight;
}

async function send(text) {
  if (!text) return;
  appendMsg({ role: "user", text, timestamp: new Date().toLocaleTimeString() });
  const fd = new FormData();
  fd.append("message", text);
  const r = await fetch("/api/message", { method: "POST", body: fd });
  if (!r.ok) {
    appendMsg({ role: "system", text: "Error: failed to talk to backend.", timestamp: "" });
    return;
  }
  const j = await r.json();
  // Replace the temporary user turn metadata with the server one (with intent).
  if (j.user_turn) {
    const userBubbles = $("#chatBody").querySelectorAll(".msg.user");
    const last = userBubbles[userBubbles.length - 1];
    if (last) {
      last.querySelector(".meta").innerHTML =
        `${escape(j.user_turn.timestamp)} · intent: <code>${escape(j.user_turn.intent || "")}</code>`;
    }
  }
  appendMsg(j.reply);
}

document.addEventListener("DOMContentLoaded", () => {
  $("#chatForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = $("#msgInput").value.trim();
    if (!text) return;
    $("#msgInput").value = "";
    await send(text);
  });
  document.querySelectorAll(".qr").forEach((b) => {
    b.addEventListener("click", () => send(b.textContent));
  });
  $("#clearBtn").addEventListener("click", async () => {
    if (!confirm("Clear the dialog?")) return;
    await fetch("/api/clear", { method: "POST" });
    location.reload();
  });
  $("#chatBody").scrollTop = $("#chatBody").scrollHeight;
});
