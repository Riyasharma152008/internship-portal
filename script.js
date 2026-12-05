// Shared helpers
const $ = (sel) => document.querySelector(sel);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = (n) => "₹" + Number(n).toLocaleString("en-IN");
const fmtDate = (iso) => new Date(iso + "T00:00:00").toLocaleDateString("en-IN",
  { day: "numeric", month: "short", year: "numeric" });
const param = (name) => new URLSearchParams(location.search).get(name);

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(body.error || "Something went wrong. Try again.");
    err.status = res.status;
    err.fields = body.fields || {};
    throw err;
  }
  return body;
}

// List page
function cardHTML(j) {
  return `<a class="card" href="internship.html?id=${j.id}" aria-label="View ${esc(j.title)} at ${esc(j.company)}">
    <span class="chip">${esc(j.domain)}</span>
    <h2>${esc(j.title)}</h2>
    <p class="co">${esc(j.company)}</p>
    <div class="meta">
      <span>${esc(j.location)}</span>
      <span>${j.duration_months} months</span>
      <span>${esc(j.work_mode)}</span>
    </div>
    <div class="perf">
      <div class="stipend">${money(j.stipend)}<small> /mo</small></div>
      <div class="due ${j.is_open ? "" : "closed"}">
        ${j.is_open ? "Apply by " + fmtDate(j.deadline) : "Applications closed"}
      </div>
    </div>
  </a>`;
}

function fillSelect(id, label, values) {
  $(id).innerHTML = `<option value="">${label}</option>` +
    values.map((v) => `<option>${esc(v)}</option>`).join("");
}

async function initList() {
  const form = $("#filters");
  const grid = $("#grid");
  const count = $("#count");

  try {
    // Load everything once to fill the city and domain dropdowns and the ticker
    const all = await api("/api/internships");
    const uniq = (key) => [...new Set(all.map((j) => j[key]))].sort();
    fillSelect("#location", "Any city", uniq("location"));
    fillSelect("#domain", "Any domain", uniq("domain"));
    const items = [...uniq("domain"), ...uniq("location")]
      .map((v) => `${esc(v)}<span>✦</span>`).join("");
    $("#ticker").innerHTML = items + items;
  } catch (err) {
    count.textContent = "";
    grid.innerHTML = `<div class="empty"><h3>Could not load internships</h3><p>${esc(err.message)}</p></div>`;
    return;
  }

  async function runSearch() {
    // Only send filters that have a value
    const params = new URLSearchParams();
    for (const [key, value] of new FormData(form)) {
      if (value) params.set(key, value);
    }
    try {
      const list = await api("/api/internships?" + params.toString());
      count.textContent = list.length === 1
        ? "1 internship found"
        : `${list.length} internships found`;
      grid.innerHTML = list.length
        ? list.map(cardHTML).join("")
        : `<div class="empty"><h3>No internships found</h3>
           <p>Try a broader word, or clear the filters to see everything.</p></div>`;
    } catch (err) {
      grid.innerHTML = `<div class="empty"><h3>Search failed</h3><p>${esc(err.message)}</p></div>`;
    }
  }

  let timer;
  const scheduleSearch = () => {
    clearTimeout(timer);
    timer = setTimeout(runSearch, 200); // wait briefly while typing
  };

  form.addEventListener("input", scheduleSearch);
  form.addEventListener("change", scheduleSearch);
  form.addEventListener("submit", (e) => { e.preventDefault(); runSearch(); });
  $("#clearFilters").addEventListener("click", () => { form.reset(); runSearch(); });

  runSearch();
}

// Detail page
async function initDetail() {
  const root = $("#detail");
  const id = Number(param("id"));

  try {
    const j = await api(`/api/internships/${id}`);
    document.title = `${j.title} · Internship Hub`;

    const applyButton = j.is_open
      ? `<a class="btn" href="apply.html?id=${j.id}">Apply now</a>`
      : `<button class="btn" disabled>Applications closed</button>`;

    root.innerHTML = `
      <div>
        <span class="chip">${esc(j.domain)}</span>
        <h1>${esc(j.title)}</h1>
        <p class="co">${esc(j.company)}</p>
        <p class="lead">${esc(j.description)}</p>
        <h2>What you will need</h2>
        <ul>${j.requirements.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
        <h2>What you get</h2>
        <ul>${j.benefits.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
      </div>
      <aside class="panel" aria-label="Summary">
        <div class="stipend">${money(j.stipend)}<small> /mo</small></div>
        <dl>
          <dt>Location</dt><dd>${esc(j.location)}</dd>
          <dt>Work mode</dt><dd>${esc(j.work_mode)}</dd>
          <dt>Duration</dt><dd>${j.duration_months} months</dd>
          <dt>Deadline</dt><dd>${fmtDate(j.deadline)}</dd>
        </dl>
        ${applyButton}
        <p class="note">${j.is_open
          ? "Check your details before you submit. Each email can apply once."
          : "This internship no longer accepts applications."}</p>
      </aside>`;
  } catch (err) {
    root.innerHTML = `<div class="empty">
      <h3>Internship not found</h3>
      <p>${esc(err.message)} <a href="index.html">Browse all internships</a></p>
    </div>`;
  }
}

// Apply page
function clearErrors() {
  document.querySelectorAll(".err").forEach((p) => (p.textContent = ""));
  document.querySelectorAll("#applyForm input, #applyForm textarea")
    .forEach((el) => el.removeAttribute("aria-invalid"));
  $("#formAlert").hidden = true;
}

function showError(err) {
  const fields = err.fields || {};
  const keys = Object.keys(fields);
  if (keys.length) {
    keys.forEach((key) => {
      $("#e-" + key).textContent = fields[key];
      $("#" + key).setAttribute("aria-invalid", "true");
    });
    $("#" + keys[0]).focus();
  } else {
    // Duplicate application, closed internship, or server problems
    $("#formAlert").textContent = err.message;
    $("#formAlert").hidden = false;
  }
}

async function initApply() {
  const id = Number(param("id"));
  const form = $("#applyForm");

  try {
    const j = await api(`/api/internships/${id}`);
    if (!j.is_open) throw new Error("Applications for this internship are closed.");
    document.title = `Apply for ${j.title} · Internship Hub`;
    $("#sub").textContent = `${j.title} at ${j.company}, ${j.location}`;
    $("#back").href = `internship.html?id=${id}`;
  } catch (err) {
    $("#sub").textContent = err.message;
    form.hidden = true;
    return;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearErrors();

    const btn = $("#submitBtn");
    btn.disabled = true;
    btn.textContent = "Sending application…";

    const payload = {
      internship_id: id,
      name: $("#name").value,
      email: $("#email").value,
      phone: $("#phone").value,
      resume: $("#resume").value,
      note: $("#note").value,
    };

    try {
      const result = await api("/api/applications", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      location.href = `success.html?app=${result.application_number}&internship=${id}`;
    } catch (err) {
      showError(err);
      btn.disabled = false;
      btn.textContent = "Submit application";
    }
  });
}

// Success page
async function initSuccess() {
  const number = param("app");
  const id = Number(param("internship"));

  if (!number) {
    $("#appId").textContent = "";
    $("#successText").textContent = "No application found. Browse internships to apply.";
    return;
  }

  $("#appId").textContent = "#" + number;
  try {
    const j = await api(`/api/internships/${id}`);
    $("#successText").textContent =
      `Your application for ${j.title} at ${j.company} is in. Keep this ID for your records.`;
  } catch (err) {
    $("#successText").textContent = "Your application is in. Keep this ID for your records.";
  }
}

// Run the function for the current page
const pages = { list: initList, detail: initDetail, apply: initApply, success: initSuccess };
(pages[document.body.dataset.page] || (() => {}))();