/* stream.js — polls /api/deals/<id>/status and updates progress UI */

const STEP_ORDER = ["extracting", "analyzing", "funding", "complete"];
const STEP_IDS = {
  extracting: "step-extracting",
  analyzing: "step-analyzing",
  funding: "step-funding",
};

function setStepDone(stepId) {
  const el = document.getElementById(stepId);
  if (!el) return;
  const icon = el.querySelector(".progress-step-icon");
  icon.classList.remove("pending", "active");
  icon.classList.add("done");
  icon.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>`;
}

function setStepActive(stepId) {
  const el = document.getElementById(stepId);
  if (!el) return;
  const icon = el.querySelector(".progress-step-icon");
  icon.classList.remove("pending", "done");
  icon.classList.add("active");
  icon.innerHTML = `<svg class="spin" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="9" stroke-dasharray="42" stroke-dashoffset="14"/></svg>`;
}

let lastStep = null;

async function poll() {
  try {
    const res = await fetch(`/api/deals/${DEAL_ID}/status`);
    if (!res.ok) { setTimeout(poll, 3000); return; }
    const data = await res.json();

    document.getElementById("status-label").textContent = data.step_label || "Processing...";

    if (data.status === "complete") {
      Object.values(STEP_IDS).forEach(setStepDone);
      window.location.href = REPORT_URL;
      return;
    }

    if (data.status === "error") {
      const errEl = document.getElementById("error-msg");
      if (errEl) {
        errEl.textContent = "Analysis failed: " + (data.error_message || "Unknown error. Please try again.");
        errEl.style.display = "block";
      }
      return;
    }

    const step = data.step;
    if (step !== lastStep) {
      const idx = STEP_ORDER.indexOf(step);
      STEP_ORDER.slice(0, idx).forEach(s => {
        if (STEP_IDS[s]) setStepDone(STEP_IDS[s]);
      });
      if (STEP_IDS[step]) setStepActive(STEP_IDS[step]);
      lastStep = step;
    }

    setTimeout(poll, 2000);
  } catch {
    setTimeout(poll, 3000);
  }
}

poll();
