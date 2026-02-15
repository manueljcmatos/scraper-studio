/**
 * ScraperStudio — Frontend Application
 * Vanilla JS dashboard logic: selector builder, API calls, preview, export.
 */

(function () {
    "use strict";

    // ── Constants ──────────────────────────────────────────────
    const API = "/api";

    // ── State ──────────────────────────────────────────────────
    const state = {
        selectors: [],
        lastResultId: null,
        lastData: [],
        jobs: [],
    };

    // ── DOM Helpers ────────────────────────────────────────────
    const $ = (sel) => document.querySelector(sel);
    const $$ = (sel) => document.querySelectorAll(sel);

    function el(tag, attrs = {}, children = []) {
        const node = document.createElement(tag);
        Object.entries(attrs).forEach(([k, v]) => {
            if (k === "class") node.className = v;
            else if (k.startsWith("data-")) node.setAttribute(k, v);
            else if (k === "textContent") node.textContent = v;
            else node[k] = v;
        });
        children.forEach((c) =>
            node.appendChild(typeof c === "string" ? document.createTextNode(c) : c)
        );
        return node;
    }

    // ── Toast Notifications ───────────────────────────────────
    function toast(message, type = "info") {
        const container = $("#toastContainer");
        if (!container) return;
        const t = el("div", { class: `toast ${type}`, textContent: message });
        container.appendChild(t);
        setTimeout(() => {
            t.style.opacity = "0";
            t.style.transform = "translateY(12px)";
            setTimeout(() => t.remove(), 300);
        }, 3500);
    }

    function setStatus(text, ok = true) {
        const indicator = $("#statusIndicator");
        if (!indicator) return;
        indicator.textContent = text;
        indicator.style.background = ok
            ? "rgba(0,214,143,.15)"
            : "rgba(255,61,113,.15)";
        indicator.style.color = ok ? "#00d68f" : "#ff3d71";
    }

    // ── API Helpers ───────────────────────────────────────────
    async function apiFetch(path, options = {}) {
        const url = `${API}${path}`;
        const config = {
            headers: { "Content-Type": "application/json" },
            ...options,
        };
        if (config.body && typeof config.body === "object") {
            config.body = JSON.stringify(config.body);
        }
        const res = await fetch(url, config);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
        return data;
    }

    // ── Selector Builder ──────────────────────────────────────
    let selectorCounter = 0;

    function addSelectorRow(name = "", selector = "", attribute = "text") {
        const id = ++selectorCounter;
        const list = $("#selectorList");
        if (!list) return;

        const row = el("div", { class: "selector-row", "data-id": String(id) });
        row.innerHTML = `
            <input type="text" class="input sel-name" placeholder="Field name" value="${escHtml(name)}" />
            <input type="text" class="input sel-selector" placeholder="CSS selector (e.g. h2.title)" value="${escHtml(selector)}" />
            <select class="input sel-attr">
                <option value="text"${attribute === "text" ? " selected" : ""}>Text</option>
                <option value="href"${attribute === "href" ? " selected" : ""}>href</option>
                <option value="src"${attribute === "src" ? " selected" : ""}>src</option>
                <option value="html"${attribute === "html" ? " selected" : ""}>HTML</option>
            </select>
            <button class="btn-remove" title="Remove">&times;</button>
        `;

        row.querySelector(".btn-remove").addEventListener("click", () => {
            row.remove();
            syncSelectors();
        });

        // Live preview on change
        row.querySelectorAll(".input").forEach((input) =>
            input.addEventListener("change", () => syncSelectors())
        );

        list.appendChild(row);
        syncSelectors();
    }

    function syncSelectors() {
        const rows = $$("#selectorList .selector-row");
        state.selectors = Array.from(rows).map((row) => ({
            name: row.querySelector(".sel-name").value.trim() || "field",
            selector: row.querySelector(".sel-selector").value.trim(),
            attribute: row.querySelector(".sel-attr").value,
        }));
    }

    function getOptions() {
        return {
            pagination_selector: ($("#optPagination") || {}).value || undefined,
            max_pages: parseInt(($("#optMaxPages") || {}).value || "1", 10),
            delay: parseFloat(($("#optDelay") || {}).value || "1"),
            proxy: ($("#optProxy") || {}).value || undefined,
        };
    }

    function escHtml(s) {
        return s
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    // ── Tabs ──────────────────────────────────────────────────
    function initTabs() {
        $$(".tab").forEach((tab) => {
            tab.addEventListener("click", () => {
                $$(".tab").forEach((t) => t.classList.remove("active"));
                tab.classList.add("active");
                const target = tab.dataset.tab;
                $$("#tabPreview, #tabTable, #tabRaw").forEach(
                    (p) => (p.style.display = "none")
                );
                const panel = $(`#tab${capitalize(target)}`);
                if (panel) panel.style.display = "block";
            });
        });
    }

    function capitalize(s) {
        return s.charAt(0).toUpperCase() + s.slice(1);
    }

    // ── Preview ───────────────────────────────────────────────
    async function runPreview() {
        const url = ($("#targetUrl") || {}).value;
        if (!url) return toast("Enter a URL first", "error");
        if (!state.selectors.length || !state.selectors[0].selector) {
            return toast("Add at least one selector", "error");
        }

        setStatus("Fetching...", true);
        try {
            const data = await apiFetch("/scrape/preview", {
                method: "POST",
                body: {
                    url,
                    selector: state.selectors[0].selector,
                    type: "css",
                },
            });
            renderPreview(data.elements || []);
            setStatus("Ready");
            toast(`Found ${data.count} matching elements`, "success");
        } catch (err) {
            setStatus("Error", false);
            toast(err.message, "error");
        }
    }

    function renderPreview(elements) {
        const container = $("#previewResults");
        const empty = $("#previewEmpty");
        if (!container || !empty) return;

        if (!elements.length) {
            container.style.display = "none";
            empty.style.display = "flex";
            return;
        }

        empty.style.display = "none";
        container.style.display = "flex";
        container.innerHTML = elements
            .map(
                (el) =>
                    `<div class="preview-item">
                        <span class="preview-item-tag">&lt;${escHtml(el.tag)}&gt;</span>
                        <span class="preview-item-text">${escHtml(el.text || "(empty)")}</span>
                    </div>`
            )
            .join("");
    }

    // ── Scrape ────────────────────────────────────────────────
    async function runScrape() {
        const url = ($("#targetUrl") || {}).value;
        if (!url) return toast("Enter a URL first", "error");

        syncSelectors();
        const selectors = state.selectors.filter((s) => s.selector);
        if (!selectors.length) return toast("Add at least one selector", "error");

        setStatus("Scraping...", true);
        const btn = $("#btnRunScrape");
        if (btn) {
            btn.disabled = true;
            btn.innerHTML = '<span class="spinner"></span> Scraping...';
        }

        try {
            const result = await apiFetch("/scrape", {
                method: "POST",
                body: { url, selectors, options: getOptions() },
            });

            state.lastData = result.data || [];
            state.lastResultId = null;

            renderTable(state.lastData);
            renderRawJson(state.lastData);
            showExportActions(state.lastData.length);

            // Switch to table tab
            $$(".tab").forEach((t) => t.classList.remove("active"));
            const tableTab = $('[data-tab="table"]');
            if (tableTab) tableTab.classList.add("active");
            $$("#tabPreview, #tabTable, #tabRaw").forEach(
                (p) => (p.style.display = "none")
            );
            const tabTable = $("#tabTable");
            if (tabTable) tabTable.style.display = "block";

            setStatus("Ready");
            toast(`Scraped ${result.count} items`, "success");
        } catch (err) {
            setStatus("Error", false);
            toast(err.message, "error");
        } finally {
            if (btn) {
                btn.disabled = false;
                btn.innerHTML = '<span class="btn-icon">&#9654;</span> Run Scraper';
            }
        }
    }

    // ── Render Table ──────────────────────────────────────────
    function renderTable(data) {
        const thead = $("#dataTableHead");
        const tbody = $("#dataTableBody");
        if (!thead || !tbody) return;

        if (!data.length) {
            thead.innerHTML = "";
            tbody.innerHTML =
                '<tr><td style="text-align:center;padding:2rem;color:#666688;">No data</td></tr>';
            return;
        }

        const keys = Object.keys(data[0]);
        thead.innerHTML = `<tr>${keys.map((k) => `<th>${escHtml(k)}</th>`).join("")}</tr>`;
        tbody.innerHTML = data
            .map(
                (row) =>
                    `<tr>${keys.map((k) => `<td title="${escHtml(String(row[k] || ""))}">${escHtml(String(row[k] || ""))}</td>`).join("")}</tr>`
            )
            .join("");
    }

    function renderRawJson(data) {
        const pre = $("#rawJson");
        if (pre) pre.textContent = JSON.stringify(data, null, 2);
    }

    function showExportActions(count) {
        const actions = $("#exportActions");
        const countEl = $("#resultCount");
        if (actions) actions.style.display = count ? "flex" : "none";
        if (countEl) countEl.textContent = `${count} rows`;
    }

    // ── Export ────────────────────────────────────────────────
    async function exportData(format) {
        if (!state.lastData.length) return toast("No data to export", "error");

        // If we have a result ID, use server export
        if (state.lastResultId) {
            window.open(`${API}/export/${state.lastResultId}?format=${format}`, "_blank");
            return;
        }

        // Client-side export fallback
        if (format === "json") {
            downloadBlob(
                JSON.stringify(state.lastData, null, 2),
                "scraped_data.json",
                "application/json"
            );
        } else if (format === "csv") {
            const keys = Object.keys(state.lastData[0]);
            const csv = [
                keys.join(","),
                ...state.lastData.map((row) =>
                    keys.map((k) => `"${String(row[k] || "").replace(/"/g, '""')}"`).join(",")
                ),
            ].join("\n");
            downloadBlob(csv, "scraped_data.csv", "text/csv");
        } else {
            toast("Excel export requires server-side result ID. Save as Job and run first.", "info");
        }
    }

    function downloadBlob(content, filename, mime) {
        const blob = new Blob([content], { type: mime });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => {
            URL.revokeObjectURL(a.href);
            a.remove();
        }, 100);
    }

    // ── Jobs ──────────────────────────────────────────────────
    async function saveJob() {
        const url = ($("#targetUrl") || {}).value;
        if (!url) return toast("Enter a URL first", "error");
        syncSelectors();

        const name = prompt("Job name:", "My Scraper") || "Untitled";

        try {
            const job = await apiFetch("/jobs", {
                method: "POST",
                body: {
                    name,
                    url,
                    selectors: state.selectors.filter((s) => s.selector),
                    options: getOptions(),
                },
            });
            state.jobs.push(job);
            renderJobs();
            toast(`Job "${job.name}" saved`, "success");
        } catch (err) {
            toast(err.message, "error");
        }
    }

    async function loadJobs() {
        try {
            state.jobs = await apiFetch("/jobs");
            renderJobs();
        } catch (_) {
            // silent
        }
    }

    function renderJobs() {
        const list = $("#jobsList");
        if (!list) return;

        if (!state.jobs.length) {
            list.innerHTML =
                '<div style="padding:1rem;text-align:center;color:#666688;">No saved jobs</div>';
            return;
        }

        list.innerHTML = state.jobs
            .map(
                (j) => `
            <div class="job-card" data-id="${j.id}">
                <div class="job-card-name">${escHtml(j.name)}</div>
                <div class="job-card-url">${escHtml(j.url || "")}</div>
                <div class="job-card-actions">
                    <button class="btn btn-sm btn-primary job-run" data-id="${j.id}">Run</button>
                    <button class="btn btn-sm btn-outline job-load" data-id="${j.id}">Load</button>
                    <button class="btn btn-sm btn-danger job-delete" data-id="${j.id}">&times;</button>
                </div>
            </div>`
            )
            .join("");

        // Bind events
        list.querySelectorAll(".job-run").forEach((btn) =>
            btn.addEventListener("click", (e) => {
                e.stopPropagation();
                runJobById(btn.dataset.id);
            })
        );
        list.querySelectorAll(".job-load").forEach((btn) =>
            btn.addEventListener("click", (e) => {
                e.stopPropagation();
                loadJobIntoBuilder(btn.dataset.id);
            })
        );
        list.querySelectorAll(".job-delete").forEach((btn) =>
            btn.addEventListener("click", (e) => {
                e.stopPropagation();
                deleteJobById(btn.dataset.id);
            })
        );
    }

    async function runJobById(id) {
        setStatus("Running job...", true);
        try {
            const result = await apiFetch(`/jobs/${id}/run`, { method: "POST" });
            state.lastData = result.data || [];
            state.lastResultId = result.result_id || null;
            renderTable(state.lastData);
            renderRawJson(state.lastData);
            showExportActions(state.lastData.length);
            setStatus("Ready");
            toast(`Job completed: ${result.count} items`, "success");
        } catch (err) {
            setStatus("Error", false);
            toast(err.message, "error");
        }
    }

    function loadJobIntoBuilder(id) {
        const job = state.jobs.find((j) => j.id === id);
        if (!job) return;

        const urlInput = $("#targetUrl");
        if (urlInput) urlInput.value = job.url || "";

        // Clear existing selectors
        const list = $("#selectorList");
        if (list) list.innerHTML = "";

        (job.selectors || []).forEach((s) =>
            addSelectorRow(s.name || "", s.selector || "", s.attribute || "text")
        );

        // Load options
        if (job.options) {
            const pagination = $("#optPagination");
            const maxPages = $("#optMaxPages");
            const delay = $("#optDelay");
            const proxy = $("#optProxy");
            if (pagination) pagination.value = job.options.pagination_selector || "";
            if (maxPages) maxPages.value = job.options.max_pages || 1;
            if (delay) delay.value = job.options.delay || 1;
            if (proxy) proxy.value = job.options.proxy || "";
        }

        toast(`Loaded job: ${job.name}`, "info");
    }

    async function deleteJobById(id) {
        if (!confirm("Delete this job?")) return;
        try {
            await apiFetch(`/jobs/${id}`, { method: "DELETE" });
            state.jobs = state.jobs.filter((j) => j.id !== id);
            renderJobs();
            toast("Job deleted", "info");
        } catch (err) {
            toast(err.message, "error");
        }
    }

    // ── Jobs Drawer Toggle ────────────────────────────────────
    function initDrawer() {
        const toggle = $("#btnToggleJobs");
        const drawer = $("#jobsDrawer");
        if (toggle && drawer) {
            toggle.addEventListener("click", () => drawer.classList.toggle("open"));
        }
    }

    // ── Init ──────────────────────────────────────────────────
    function init() {
        // Only run on dashboard
        if (!document.body.classList.contains("dashboard-page")) return;

        initTabs();
        initDrawer();

        // Add initial selector row
        addSelectorRow("title", "", "text");

        // Bind buttons
        const btnAdd = $("#btnAddSelector");
        if (btnAdd) btnAdd.addEventListener("click", () => addSelectorRow());

        const btnFetch = $("#btnFetchPreview");
        if (btnFetch) btnFetch.addEventListener("click", runPreview);

        const btnRun = $("#btnRunScrape");
        if (btnRun) btnRun.addEventListener("click", runScrape);

        const btnSave = $("#btnSaveJob");
        if (btnSave) btnSave.addEventListener("click", saveJob);

        // Export buttons
        $$("#exportActions .btn").forEach((btn) => {
            const fmt = btn.dataset.format;
            if (fmt) btn.addEventListener("click", () => exportData(fmt));
        });

        // Load saved jobs
        loadJobs();
    }

    // Boot
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();
