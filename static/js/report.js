/* report.js — scorecard, Chart.js unit economics, accordion */

// ── CHART.JS — CAC vs LTV ────────────────────────────────────────
const cac = UE_DATA?.cac?.value;
const ltv = UE_DATA?.ltv?.value;
const runway = UE_DATA?.runway_months?.value;

if (document.getElementById("cac-ltv-chart")) {
  if (cac !== null && cac !== undefined && ltv !== null && ltv !== undefined) {
    new Chart(document.getElementById("cac-ltv-chart"), {
      type: "bar",
      data: {
        labels: ["CAC", "LTV"],
        datasets: [{
          data: [cac, ltv],
          backgroundColor: [
            ltv > cac ? "rgba(239,68,68,0.7)" : "rgba(239,68,68,0.7)",
            "rgba(34,197,94,0.7)"
          ],
          borderColor: ["#EF4444", "#22C55E"],
          borderWidth: 2,
          borderRadius: 6,
        }]
      },
      options: {
        responsive: true,
        plugins: { legend: { display: false } },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: "rgba(255,255,255,0.06)" },
            ticks: { color: "#94A3B8" },
          },
          x: { grid: { display: false }, ticks: { color: "#F1F5F9" } }
        }
      }
    });
  } else {
    document.getElementById("cac-ltv-chart").closest(".ue-chart-box").innerHTML =
      "<h4>CAC vs LTV</h4><p class='chart-na'>Insufficient data to compute</p>";
  }
}

// ── CHART.JS — RUNWAY ────────────────────────────────────────────
if (document.getElementById("runway-chart")) {
  if (runway !== null && runway !== undefined) {
    const runwayColor = runway >= 18 ? "rgba(34,197,94,0.7)" : runway >= 6 ? "rgba(245,158,11,0.7)" : "rgba(239,68,68,0.7)";
    new Chart(document.getElementById("runway-chart"), {
      type: "bar",
      data: {
        labels: ["Runway"],
        datasets: [{
          label: "Months",
          data: [runway],
          backgroundColor: [runwayColor],
          borderColor: [runwayColor.replace("0.7", "1")],
          borderWidth: 2,
          borderRadius: 6,
        }]
      },
      options: {
        responsive: true,
        indexAxis: "y",
        plugins: { legend: { display: false } },
        scales: {
          x: {
            beginAtZero: true,
            max: Math.max(runway * 1.4, 24),
            grid: { color: "rgba(255,255,255,0.06)" },
            ticks: { color: "#94A3B8", callback: v => v + " mo" },
          },
          y: { grid: { display: false }, ticks: { color: "#F1F5F9" } }
        }
      }
    });
  } else {
    document.getElementById("runway-chart").closest(".ue-chart-box").innerHTML =
      "<h4>Runway</h4><p class='chart-na'>Insufficient data to compute</p>";
  }
}

// ── ACCORDION ────────────────────────────────────────────────────
document.querySelectorAll(".accordion-header").forEach(btn => {
  btn.addEventListener("click", () => {
    const targetId = btn.dataset.target;
    const body = document.getElementById(targetId);
    const chevron = btn.querySelector(".accordion-chevron");
    const isOpen = body.style.display !== "none";
    body.style.display = isOpen ? "none" : "block";
    chevron.style.transform = isOpen ? "rotate(0deg)" : "rotate(180deg)";
  });
});
