/* analyse.js — sector selection, upload rows, form submission */

let dealId = null;
let selectedSector = "general";
const uploaded = {};  // doc_type → {id, filename}

// ── SECTOR TILES ─────────────────────────────────────────────────
document.querySelectorAll(".sector-tile").forEach(tile => {
  tile.addEventListener("click", () => {
    document.querySelectorAll(".sector-tile").forEach(t => t.classList.remove("selected"));
    tile.classList.add("selected");
    selectedSector = tile.dataset.value;
    checkRunnable();
  });
});

// ── UPLOAD ROWS ──────────────────────────────────────────────────
document.querySelectorAll(".upload-row").forEach(row => {
  const input = row.querySelector(".upload-file-input");
  const docType = row.dataset.docType;

  row.addEventListener("click", (e) => {
    if (e.target !== input) input.click();
  });

  input.addEventListener("change", async () => {
    const file = input.files[0];
    if (!file) return;
    await ensureDeal();
    if (!dealId) return;
    await uploadFile(file, docType, row);
    checkRunnable();
  });

  // drag-drop
  row.addEventListener("dragover", e => { e.preventDefault(); row.classList.add("drag-over"); });
  row.addEventListener("dragleave", () => row.classList.remove("drag-over"));
  row.addEventListener("drop", async (e) => {
    e.preventDefault();
    row.classList.remove("drag-over");
    const file = e.dataTransfer.files[0];
    if (!file) return;
    await ensureDeal();
    if (!dealId) return;
    await uploadFile(file, docType, row);
    checkRunnable();
  });
});

async function ensureDeal() {
  if (dealId) return;
  const name = document.getElementById("startup-name").value.trim();
  if (!name) {
    showError("Please enter the startup name first.");
    document.getElementById("startup-name").focus();
    return;
  }
  const body = {
    name,
    website_url: (document.getElementById("website-url") || {}).value || null,
    additional_context: (document.getElementById("context") || {}).value || null,
    industry: selectedSector,
  };
  try {
    const res = await fetch("/api/deals", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) { showError(data.error || "Failed to create deal."); return; }
    dealId = data.id;
  } catch (e) {
    showError("Network error. Please try again.");
  }
}

async function uploadFile(file, docType, row) {
  const statusEl = row.querySelector(".upload-row-action");
  statusEl.textContent = "Uploading...";
  row.classList.add("uploading");

  const fd = new FormData();
  fd.append("file", file);
  fd.append("doc_type", docType);

  try {
    const res = await fetch(`/api/deals/${dealId}/upload`, { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) {
      statusEl.textContent = "Upload failed";
      row.classList.remove("uploading");
      showError(data.error || "Upload failed.");
      return;
    }
    uploaded[docType] = { id: data.id, filename: file.name };
    row.classList.remove("uploading");
    row.classList.add("uploaded");
    statusEl.innerHTML = `<span class="upload-tick">✓</span> ${file.name}`;
  } catch {
    statusEl.textContent = "Upload failed";
    row.classList.remove("uploading");
  }
}

// ── RUN BUTTON ────────────────────────────────────────────────────
function checkRunnable() {
  const name = (document.getElementById("startup-name") || {}).value || "";
  const hasSector = !!selectedSector;
  const hasName = name.trim().length > 0;
  const btn = document.getElementById("run-btn");
  if (btn) btn.disabled = !(hasName && (MODE === "memo" || hasSector));
}

document.getElementById("startup-name")?.addEventListener("input", checkRunnable);

document.getElementById("run-btn")?.addEventListener("click", async () => {
  await ensureDeal();
  if (!dealId) return;
  const btn = document.getElementById("run-btn");
  btn.disabled = true;
  btn.textContent = "Starting analysis...";
  try {
    const res = await fetch(`/api/deals/${dealId}/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: (window.CHECK_getApiKey && window.CHECK_getApiKey()) || "" }),
    });
    if (!res.ok) {
      const d = await res.json();
      if (d.error === "api_key_required") {
        showError("Add your Anthropic API key to run an analysis.");
        window.CHECK_openApiKeyModal && window.CHECK_openApiKeyModal();
      } else {
        showError(d.error || "Failed to start analysis.");
      }
      btn.disabled = false;
      btn.textContent = "Run Due Diligence →";
      return;
    }
    window.location.href = `/deals/${dealId}/processing`;
  } catch {
    showError("Network error. Please try again.");
    btn.disabled = false;
  }
});

function showError(msg) {
  const el = document.getElementById("error-banner");
  if (!el) return;
  el.textContent = msg;
  el.style.display = "block";
  setTimeout(() => el.style.display = "none", 6000);
}

// initial state
checkRunnable();
