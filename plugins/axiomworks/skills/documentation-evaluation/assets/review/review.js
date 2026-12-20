"use strict";

const byId = (id) => document.getElementById(id);
const report = JSON.parse(byId("report-data").textContent);
const { dimensions, scores } = report;
const issues = report.issues.sort((a, b) => a.severity.localeCompare(b.severity));
const issueMap = new Map(issues.map((item) => [item.id, item]));
const labels = new Map(dimensions.map((item) => [item.id, item.name]));
const choices = ["采纳", "部分采纳", "讨论", "保留", "自定义", "暂缓", "需验证", "转研发", "已解决"];
const storageKey = "axiomworks.review.v1." + JSON.stringify([report.report_id, report.revision]);
const themeKey = "axiomworks.review.theme";
const smallScreen = matchMedia("(max-width: 760px)");
const number = new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 2 });
const decisions = new Map();
const issueButtons = new Map();
const filters = ["search", "severity", "dimension", "decision"].map(byId);
let active = null;
let filtered = [];
let pendingImport = null;
let toastTimer;
let saveAvailable = true;
let dirtyFilter = false;

function text(id, value) {
  byId(id).textContent = value;
}

function node(tag, className, value = "") {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = value;
  return element;
}

function toast(message) {
  clearTimeout(toastTimer);
  text("toast", message);
  byId("toast").hidden = false;
  toastTimer = setTimeout(() => { byId("toast").hidden = true; }, 4500);
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const label = theme === "dark" ? "切换浅色主题" : "切换深色主题";
  byId("theme").setAttribute("aria-label", label);
  byId("theme").title = label;
}

function readTheme() {
  try {
    const preference = localStorage.getItem(themeKey);
    if (["dark", "light"].includes(preference)) return preference;
  } catch {
    // System preference still works in private file viewers.
  }
  return matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function packageDecisions() {
  return {
    schema_version: 1,
    report_id: report.report_id,
    revision: report.revision,
    exported_at: new Date().toISOString(),
    decisions: Array.from(decisions.values()),
  };
}

function save() {
  try {
    localStorage.setItem(storageKey, JSON.stringify(packageDecisions()));
    saveAvailable = true;
  } catch {
    saveAvailable = false;
  }
  showSaveStatus();
}

function showSaveStatus() {
  byId("save-status").classList.toggle("warning", !saveAvailable);
  text("save-status", saveAvailable ? (decisions.size ? "已保存到本机" : "本机自动保存") : "仅当前页保存，请导出决策");
}

function exportDecisions() {
  const body = JSON.stringify(packageDecisions(), null, 2) + "\n";
  const url = URL.createObjectURL(new Blob([body], { type: "application/json;charset=utf-8" }));
  const download = node("a");
  download.href = url;
  const slug = [report.report_id, report.revision].join("-").replace(/[^\p{L}\p{N}_.-]+/gu, "-");
  download.download = "decisions-" + slug.slice(0, 100) + ".json";
  document.body.append(download);
  download.click();
  download.remove();
  setTimeout(() => URL.revokeObjectURL(url), 15000);
}

function validateDecisions(data) {
  if (data?.schema_version !== 1 || typeof data.revision !== "string" ||
      !data.revision.trim() || !Array.isArray(data.decisions)) {
    throw new Error("请选择由评审页导出的决策 JSON。");
  }
  if (data.report_id !== report.report_id) {
    throw new Error("项目标识不匹配，请选择本项目的决策文件。");
  }
  const ids = new Set();
  const records = [];
  let skipped = 0;
  for (const item of data.decisions) {
    if (!item || typeof item.id !== "string" || !item.id.trim() || ids.has(item.id) ||
        !["", ...choices].includes(item.decision) || typeof item.note !== "string" ||
        (!item.decision && !item.note.trim()) || typeof item.fingerprint !== "string" ||
        typeof item.updated_at !== "string" || !Number.isFinite(Date.parse(item.updated_at)) ||
        (item.needs_retest !== undefined && typeof item.needs_retest !== "boolean")) {
      throw new Error("决策记录缺失、重复或格式错误，请检查导出的原始文件。");
    }
    ids.add(item.id);
    const issue = issueMap.get(item.id);
    if (!issue) {
      skipped += 1;
      continue;
    }
    records.push({
      id: item.id,
      decision: item.decision,
      note: item.note,
      updated_at: item.updated_at,
      fingerprint: item.fingerprint,
      needs_retest: Boolean(item.needs_retest) || data.revision !== report.revision ||
        issue.fingerprint !== item.fingerprint,
    });
  }
  return { records, skipped };
}

function restore() {
  try {
    const raw = localStorage.getItem(storageKey);
    if (raw) {
      const { records } = validateDecisions(JSON.parse(raw));
      for (const record of records) decisions.set(record.id, record);
    }
    // Browsers can allow storage reads while refusing writes on file URLs.
    const probe = storageKey + ".probe";
    localStorage.setItem(probe, "1");
    localStorage.removeItem(probe);
  } catch {
    saveAvailable = false;
  }
  showSaveStatus();
}

async function prepareImport(file) {
  if (!file) return;
  try {
    const contents = await file.text();
    const { records, skipped } = validateDecisions(JSON.parse(contents));
    if (!records.length) {
      toast("文件中没有可匹配的决策，请核对问题 ID。");
      return;
    }
    const overwrite = records.filter((record) => decisions.has(record.id)).length;
    const retest = records.filter((record) => record.needs_retest).length;
    pendingImport = records;
    byId("import-summary").replaceChildren(
      node("p", "", "本次将导入 " + records.length + " 条记录，覆盖其中 " + overwrite + " 条已有记录。"),
      node("p", "", "版本或证据变化的 " + retest + " 条记录将标为待复验。另有 " + skipped + " 条问题 ID 不匹配，已跳过。"),
    );
    byId("import-dialog").showModal();
  } catch (error) {
    toast(error instanceof SyntaxError ? "JSON 格式错误，请重新选择决策文件。" : error.message);
  }
}

function applyImport() {
  if (!pendingImport) return;
  for (const record of pendingImport) decisions.set(record.id, record);
  const count = pendingImport.length;
  pendingImport = null;
  byId("import-dialog").close();
  save();
  showView("issues");
  resetFilters();
  displayProgress();
  toast("已导入 " + count + " 条评审记录。");
}

function decisionLabel(record) {
  if (record?.needs_retest) return "待复验";
  return record?.decision || "待决策";
}

function displayMetrics() {
  document.title = report.title + " · AxiomWorks / Review";
  text("title", report.title);
  text("revision", report.revision);
  const date = report.generated_at.match(/^\d{4}-\d{2}-\d{2}/)?.[0];
  text("scope", [report.scope, date].filter(Boolean).join("   ·   "));
  const applicable = scores.applicable_weight > 0;
  text("score", scores.score === null ? "—" : number.format(scores.score));
  const note = !applicable ? "全部维度不适用" : scores.coverage === 100 ? "适用维度已全覆盖" :
    scores.score === null ? "等待验证证据" : "仅计已验证维度";
  text("score-note", note);
  text("coverage", applicable ? number.format(scores.coverage) : "—");
  byId("coverage-unit").hidden = !applicable;
  byId("coverage-meter").style.setProperty("--progress", (scores.coverage || 0) + "%");
  text("weights", "权重 " + scores.verified_weight + " / " + scores.applicable_weight);
  text("block-count", scores.blockers);
  byId("blockers").classList.toggle("alert", scores.blockers > 0);
  text("block-note", "P0  " + scores.severity_counts.P0 + " 项   ·   P1  " + scores.severity_counts.P1 + " 项");
  text("issue-total", "/ " + issues.length);
  text("issue-count", issues.length);
  const verified = dimensions.filter((dimension) => dimension.status === "verified").length;
  const na = dimensions.filter((dimension) => dimension.status === "na").length;
  text("score-description", "已验证 " + verified + " 项，未验证 " + (dimensions.length - verified - na) +
       " 项，不适用 " + na + " 项。");
}

function displayProgress() {
  const count = Array.from(decisions.values()).filter((item) => item.decision && !item.needs_retest).length;
  text("completed", count);
  text("pending", issues.length ? "剩余 " + (issues.length - count) + " 项" : "暂无问题");
  byId("done-meter").style.setProperty("--progress", (issues.length ? 100 * count / issues.length : 0) + "%");
}

function renderDimensions() {
  for (const dimension of dimensions) {
    const { id, name, score, weight, status, evidence } = dimension;
    const nameText = id + " " + name;
    byId("dimension").append(new Option(nameText, id));
    const row = node("section", "dimension-row");
    const heading = node("div", "dimension-heading");
    heading.append(node("span", "dimension-code", id), node("h3", "", name), node("span", "dim-weight", "权重 " + weight));
    const value = node("div", "dimension-value " + status);
    if (status === "verified") {
      const bar = node("span", "meter");
      bar.style.setProperty("--progress", score + "%");
      value.append(node("strong", "", number.format(score) + " 分"), bar);
    } else {
      value.append(node("span", "", status === "na" ? "不适用" : "未验证"));
    }
    const count = issues.filter((item) => item.dimension === id).length;
    const action = node("button", "text-button", count ? count + " 个问题 →" : "无记录");
    action.disabled = !count;
    action.addEventListener("click", () => {
      showView("issues");
      resetFilters("dimension", id);
    });
    row.append(heading, value, node("p", "dimension-evidence", evidence || "等待补充验证记录"), action);
    byId("dimension-rows").append(row);
  }
}

function describeLocation(issue) {
  return [issue.path, issue.line ? "第 " + issue.line + " 行" : ""].filter(Boolean).join(" · ");
}

function makeIssueButtons() {
  for (const issue of issues) {
    const button = node("button", "issue");
    const row = node("span", "issue-line");
    row.append(node("span", "priority " + issue.severity, issue.severity),
               node("span", "category", labels.get(issue.dimension)), node("span", "issue-state"));
    button.append(row, node("strong", "", issue.title), node("span", "issue-path", describeLocation(issue) || issue.id));
    button.addEventListener("click", () => openIssue(issue));
    issueButtons.set(issue.id, button);
  }
}

function refreshButton(issue) {
  const button = issueButtons.get(issue.id);
  const status = button.querySelector(".issue-state");
  const record = decisions.get(issue.id);
  status.textContent = decisionLabel(record);
  status.classList.toggle("filled", Boolean(record?.decision));
  button.setAttribute("aria-current", String(issue === active));
}

function matches(issue) {
  const severity = byId("severity").value;
  const dimension = byId("dimension").value;
  const choice = byId("decision").value;
  const query = byId("search").value.trim().toLowerCase();
  if (severity === "block" && !["P0", "P1"].includes(issue.severity)) return false;
  if (severity && severity !== "block" && severity !== issue.severity) return false;
  if (dimension && dimension !== issue.dimension) return false;
  const record = decisions.get(issue.id);
  if (choice === "undecided" && (record?.decision || record?.needs_retest)) return false;
  if (choice === "retest" && !record?.needs_retest) return false;
  if (choice === "decided" && (!record?.decision || record.needs_retest)) return false;
  if (choices.includes(choice) && (record?.decision !== choice || record.needs_retest)) return false;
  if (!query) return true;
  return [issue.id, issue.title, issue.severity, issue.dimension, labels.get(issue.dimension),
    issue.path, issue.original, issue.problem, issue.evidence, issue.suggestion, issue.retest,
    ...issue.feedback.flatMap((item) => [item.role, item.text]), record?.decision, record?.note]
    .some((value) => value?.toLowerCase().includes(query));
}

function filterIssues() {
  dirtyFilter = false;
  filtered = issues.filter(matches);
  if (!filtered.includes(active)) active = filtered[0] || null;
  text("result-count", "显示 " + filtered.length + " / " + issues.length + " 项");
  const list = byId("issue-list");
  list.replaceChildren();
  for (const issue of filtered) {
    refreshButton(issue);
    list.append(issueButtons.get(issue.id));
  }
  byId("panels").hidden = !active;
  byId("empty").hidden = Boolean(active);
  byId("reset").disabled = filters.every((filter) => !filter.value);
  if (!active) {
    const empty = byId("empty");
    empty.querySelector("h2").textContent = issues.length ? "没有匹配的问题" : "本轮没有记录问题";
    empty.querySelector("p").textContent = issues.length ? "调整关键词或清除筛选后重试。" : "请在评估维度中查看当前验证范围。";
    byId("empty-reset").hidden = !issues.length;
  } else {
    showIssue();
  }
  backToList();
}

function resetFilters(key, value) {
  for (const filter of filters) filter.value = filter.id === key ? value : "";
  active = null;
  filterIssues();
}

function backToList() {
  byId("panels").classList.remove("expanded");
  if (dirtyFilter) filterIssues();
}

function openIssue(issue) {
  if (dirtyFilter && issue !== active) filterIssues();
  const previous = active;
  active = issue;
  if (previous) refreshButton(previous);
  refreshButton(active);
  showIssue();
  byId("panels").classList.add("expanded");
  if (smallScreen.matches) {
    byId("detail").focus({ preventScroll: true });
    byId("detail").scrollIntoView({ block: "start" });
  }
}

function showIssue() {
  text("detail-id", active.id);
  text("detail-priority", active.severity);
  byId("detail-priority").className = "priority " + active.severity;
  text("detail-dimension", active.dimension + " " + labels.get(active.dimension));
  text("detail-title", active.title);
  const locationText = describeLocation(active);
  byId("detail-path").parentElement.hidden = !locationText;
  text("detail-path", locationText);
  byId("original-entry").hidden = !active.original;
  text("original", active.original);
  for (const field of ["problem", "evidence", "suggestion", "retest"]) {
    text(field, active[field] || "待补充");
  }
  byId("feedback-entry").hidden = !active.feedback.length;
  byId("feedback").replaceChildren();
  for (const feedback of active.feedback) {
    const line = node("p");
    line.append(node("b", "", feedback.role), node("span", "", feedback.text));
    byId("feedback").append(line);
  }
  byId("note").value = decisions.get(active.id)?.note || "";
  byId("blocker-note").hidden = !["P0", "P1"].includes(active.severity);
  const index = filtered.indexOf(active);
  text("position", (index + 1) + " / " + filtered.length);
  byId("prev").disabled = index <= 0;
  byId("next").disabled = index >= filtered.length - 1;
  updateEditor();
}

function updateEditor() {
  const record = decisions.get(active.id);
  const prior = byId("prior");
  prior.hidden = !record?.needs_retest;
  if (record?.needs_retest) {
    prior.textContent = "原记录为“" + (record.decision || "仅批注") + "”。版本或证据已更新，请复验后重新选择。";
  }
  for (const button of byId("choices").children) {
    const selected = record?.decision === button.textContent && !record.needs_retest;
    button.setAttribute("aria-pressed", String(selected));
  }
  byId("note").placeholder = record?.decision === "自定义" ?
    "填写自定义决定、替换文案或执行要求…" : "补充理由、修改要求或复验结果…";
  byId("clear").disabled = !record?.decision;
  text("record-status", decisionLabel(record));
}

function editRecord(decision) {
  const previous = decisions.get(active.id);
  const note = byId("note").value;
  const value = decision ?? previous?.decision ?? "";
  if (value || note.trim()) {
    decisions.set(active.id, {
      id: active.id, decision: value, note, updated_at: new Date().toISOString(),
      fingerprint: active.fingerprint, needs_retest: decision === undefined && Boolean(previous?.needs_retest),
    });
  } else {
    decisions.delete(active.id);
  }
  save();
  refreshButton(active);
  updateEditor();
  displayProgress();
  // Keep an edited item open until the reviewer navigates away, even if its status changed.
  dirtyFilter = !matches(active);
  if (dirtyFilter) text("record-status", "已更新，切换后刷新筛选");
  byId("next").disabled = !dirtyFilter && filtered.at(-1) === active;
}

function navigate(direction) {
  const next = filtered[filtered.indexOf(active) + direction];
  if (dirtyFilter) filterIssues();
  if (next && filtered.includes(next)) openIssue(next);
  else if (active && direction > 0 && filtered.length) openIssue(active);
}

function showView(view) {
  for (const name of ["issues", "dimensions"]) {
    byId(name + "-tab").setAttribute("aria-pressed", String(name === view));
    byId(name + "-view").hidden = name !== view;
  }
  if (view === "issues") backToList();
}

function bindControls() {
  for (const choice of choices) {
    const button = node("button", "", choice);
    button.addEventListener("click", () => editRecord(choice));
    byId("choices").append(button);
    byId("decision").append(new Option(choice, choice));
  }
  for (const filter of filters) filter.addEventListener("input", filterIssues);
  for (const view of ["issues", "dimensions"]) {
    byId(view + "-tab").addEventListener("click", () => showView(view));
  }
  for (const id of ["reset", "empty-reset"]) byId(id).addEventListener("click", () => resetFilters());
  byId("blockers").addEventListener("click", () => {
    showView("issues");
    resetFilters("severity", "block");
  });
  byId("note").addEventListener("input", () => editRecord());
  byId("clear").addEventListener("click", () => editRecord(""));
  byId("prev").addEventListener("click", () => navigate(-1));
  byId("next").addEventListener("click", () => navigate(1));
  document.querySelector(".back").addEventListener("click", () => {
    backToList();
    byId("issues-tab").scrollIntoView({ block: "start" });
  });
  byId("theme").addEventListener("click", () => {
    const current = document.documentElement.dataset.theme;
    setTheme(current === "dark" ? "light" : "dark");
    try {
      localStorage.setItem(themeKey, document.documentElement.dataset.theme);
    } catch {
      toast("主题已切换，仅本次打开有效。");
    }
  });
  for (const close of document.querySelectorAll(".close")) {
    close.addEventListener("click", () => close.closest("dialog").close());
  }
  byId("workflow").addEventListener("click", () => byId("workflow-dialog").showModal());
  byId("workflow-export").addEventListener("click", exportDecisions);
  byId("export").addEventListener("click", exportDecisions);
  byId("import").addEventListener("click", () => byId("decision-file").click());
  byId("decision-file").addEventListener("change", (event) => {
    const file = event.target.files[0];
    event.target.value = "";
    prepareImport(file);
  });
  byId("confirm-import").addEventListener("click", applyImport);
  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey &&
        !event.target.matches("textarea,input,select") && !document.querySelector("dialog[open]")) {
      event.preventDefault();
      showView("issues");
      byId("search").focus();
    }
  });
}

setTheme(readTheme());
restore();
bindControls();
displayMetrics();
displayProgress();
renderDimensions();
makeIssueButtons();
filterIssues();
