function switchTab(target) {
  document.querySelectorAll(".nav-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === target));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${target}`));
}

async function loadRegistry() {
  const [regRes, svcRes] = await Promise.all([fetch("/v1/registry"), fetch("/v1/services")]);
  if (regRes.ok) {
    const data = await regRes.json();
    document.getElementById("health-pill").classList.add("online");
    document.getElementById("health-text").textContent = "v3.0 Gateway";
    document.getElementById("promo-pill").textContent = `Promoted: ${data.promoted_count}/${data.total}`;
    document.getElementById("reg-grid").innerHTML = data.models.map((m) => `
      <section class="panel">
        <div class="panel-header"><h3>${m.project}</h3><span class="status-pill">${m.status}</span></div>
        <p class="metric-label">Artifact: ${m.artifact}</p>
        <p class="metric-label">Gate: ${m.gate_rule}</p>
        ${m.detail ? `<p class="metric-label">${m.detail}</p>` : ""}
      </section>`).join("");
  }
  if (svcRes.ok) {
    document.getElementById("svc-pre").textContent = JSON.stringify(await svcRes.json(), null, 2);
  }
}

async function runDrift(shift) {
  const [singleRes, auditRes] = await Promise.all([
    fetch(`/v1/drift/check?shift=${shift}`),
    fetch(`/v1/drift/audit?shift=${shift}`),
  ]);
  if (!singleRes.ok || !auditRes.ok) return;
  const d = await singleRes.json();
  const a = await auditRes.json();
  document.getElementById("d-psi").textContent = a.max_psi;
  document.getElementById("d-status").textContent = a.overall_status;
  document.getElementById("d-ks").textContent = d.ks_p_value;
  document.getElementById("d-mean").textContent = `${d.ref_mean} → ${d.cur_mean}`;
  document.getElementById("drift-pre").textContent = JSON.stringify({ score_drift: d, feature_audit: a }, null, 2);
}

document.querySelectorAll(".nav-tab").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));
document.querySelectorAll(".preset-btn").forEach((b) => b.addEventListener("click", () => runDrift(b.dataset.shift)));
loadRegistry();
runDrift(0.0);
