const plan = window.STUDY_PLAN;
const PROGRESS_ENDPOINT = "/api/progress";
const NOTES_ENDPOINT = "/api/notes";
const GENERIC_MODES = new Set(["概念学习", "源码分析", "实验实现", "图谱整理", "表达与输出", "复盘输出"]);

const phaseMap = new Map(plan.phases.map((phase) => [phase.number, phase]));
const weekMap = new Map(plan.weeks.map((week) => [week.number, week]));
const dayMap = new Map(plan.days.map((day) => [day.number, day]));
const daysByWeek = new Map(plan.weeks.map((week) => [week.number, week.day_numbers.map((number) => dayMap.get(number))]));
const daysByPhase = new Map(
  plan.phases.map((phase) => [phase.number, plan.days.filter((day) => day.phase_number === phase.number)])
);

const state = {
  screen: "overview",
  view: "days",
  search: "",
  phase: "all",
  week: "all",
  activeDay: 1,
  activeWeek: 1,
  activePhase: 1,
  detailSection: "",
  progress: normalizeProgress({}),
  progressLoaded: false,
  progressError: "",
  syncPending: false,
  notes: {},
};

const els = {
  statCompleted: document.querySelector("[data-stat-completed]"),
  statCompletedSub: document.querySelector("[data-stat-completed-sub]"),
  statRemaining: document.querySelector("[data-stat-remaining]"),
  statRate: document.querySelector("[data-stat-rate]"),
  statRateSub: document.querySelector("[data-stat-rate-sub]"),
  statNextDay: document.querySelector("[data-stat-next-day]"),
  statNextTitle: document.querySelector("[data-stat-next-title]"),
  meterCaption: document.querySelector("[data-meter-caption]"),
  overallProgressFill: document.querySelector("[data-overall-progress-fill]"),
  phaseProgressList: document.querySelector("[data-phase-progress-list]"),
  viewTabs: document.querySelector("[data-view-tabs]"),
  searchInput: document.querySelector("[data-search-input]"),
  phaseFilters: document.querySelector("[data-phase-filters]"),
  weekSelect: document.querySelector("[data-week-select]"),
  scopeProgress: document.querySelector("[data-scope-progress]"),
  quickSummary: document.querySelector("[data-quick-summary]"),
  recentCompleted: document.querySelector("[data-recent-completed]"),
  recentCount: document.querySelector("[data-recent-count]"),
  listTitle: document.querySelector("[data-list-title]"),
  listSubtitle: document.querySelector("[data-list-subtitle]"),
  resultCount: document.querySelector("[data-result-count]"),
  itemList: document.querySelector("[data-item-list]"),
  detail: document.querySelector("[data-detail]"),
  screenTabs: [...document.querySelectorAll("[data-set-screen]")],
  screenPanels: [...document.querySelectorAll("[data-screen-panel]")],
  serviceOverlay: document.querySelector("[data-service-overlay]"),
  serviceOverlayMessage: document.querySelector("[data-service-overlay-message]"),
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function normalizeProgress(raw) {
  const completedAt = {};
  const completedDays = Array.isArray(raw?.completedDays)
    ? raw.completedDays
        .map((value) => Number(value))
        .filter((value) => Number.isInteger(value) && value >= 1 && value <= plan.meta.days)
    : [];

  const uniqueCompleted = [...new Set(completedDays)];

  if (raw?.completedAt && typeof raw.completedAt === "object") {
    Object.entries(raw.completedAt).forEach(([key, value]) => {
      const dayNumber = Number(key);
      if (!uniqueCompleted.includes(dayNumber)) {
        return;
      }
      completedAt[dayNumber] = typeof value === "string" ? value : new Date().toISOString();
    });
  }

  return {
    completedDays: uniqueCompleted.sort((a, b) => a - b),
    completedAt,
  };
}

function errorMessage(error) {
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return "未知错误";
}

function setProgress(progress) {
  state.progress = normalizeProgress(progress);
}

function createEmptyNoteState() {
  return {
    dayNumber: null,
    content: "",
    draft: "",
    updatedAt: null,
    loaded: false,
    loading: false,
    saving: false,
    error: "",
  };
}

function noteState(dayNumber) {
  const key = String(dayNumber);
  if (!state.notes[key]) {
    state.notes[key] = createEmptyNoteState();
    state.notes[key].dayNumber = Number(dayNumber);
  }
  return state.notes[key];
}

function noteHasUnsavedChanges(note) {
  return (note?.draft ?? "") !== (note?.content ?? "");
}

function applyNotePayload(dayNumber, payload) {
  const note = noteState(dayNumber);
  note.dayNumber = Number(dayNumber);
  note.content = typeof payload?.content === "string" ? payload.content : "";
  note.draft = note.content;
  note.updatedAt = typeof payload?.updatedAt === "string" ? payload.updatedAt : null;
  note.loaded = true;
  note.loading = false;
  note.saving = false;
  note.error = "";
  return note;
}

function serviceOverlayMessage() {
  if (!state.progressError) {
    return "";
  }

  if (window.location.protocol === "file:") {
    return "你当前是通过 file:// 直接打开页面。这样无法连接本地 SQLite 服务。请先运行 python3 server.py，再访问 http://127.0.0.1:8000/index.html";
  }

  return `当前无法连接本地 Python 服务：${state.progressError}。请先运行 python3 server.py，然后刷新或点击“重试连接”。`;
}

function renderServiceOverlay() {
  const visible = Boolean(state.progressError);

  document.body.classList.toggle("has-service-overlay", visible);
  els.serviceOverlay.classList.toggle("is-hidden", !visible);
  els.serviceOverlayMessage.textContent = serviceOverlayMessage();
}

function renderScreenState() {
  els.screenTabs.forEach((button) => {
    button.classList.toggle("is-active", button.dataset.setScreen === state.screen);
  });

  els.screenPanels.forEach((panel) => {
    panel.classList.toggle("is-hidden", panel.dataset.screenPanel !== state.screen);
  });
}

function completedSet() {
  return new Set(state.progress.completedDays);
}

function isDayCompleted(dayNumber) {
  return completedSet().has(dayNumber);
}

async function requestJson(url, options = {}) {
  let response;

  try {
    response = await fetch(url, {
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
      ...options,
    });
  } catch (error) {
    throw new Error("无法连接本地 Python 服务，请先运行 python3 server.py");
  }

  let payload = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    payload = await response.json();
  }

  if (!response.ok) {
    throw new Error(payload?.error || `请求失败：${response.status}`);
  }

  return payload;
}

async function loadProgressFromServer() {
  const progress = await requestJson(PROGRESS_ENDPOINT);
  setProgress(progress);
  state.progressLoaded = true;
  state.progressError = "";
}

async function loadDayNote(dayNumber, options = {}) {
  const note = noteState(dayNumber);
  const force = Boolean(options.force);

  if (note.loading || (note.loaded && !force)) {
    return;
  }

  note.loading = true;
  note.error = "";

  try {
    const payload = await requestJson(`${NOTES_ENDPOINT}/day/${dayNumber}`);
    applyNotePayload(dayNumber, payload);
    state.progressError = "";
  } catch (error) {
    note.loading = false;
    note.error = errorMessage(error);
    state.progressError = note.error;
  }

  render();
}

async function saveDayNote(dayNumber) {
  const note = noteState(dayNumber);
  note.saving = true;
  note.error = "";
  render();

  try {
    const payload = await requestJson(`${NOTES_ENDPOINT}/day/${dayNumber}`, {
      method: "PUT",
      body: JSON.stringify({ content: note.draft }),
    });
    applyNotePayload(dayNumber, payload);
    state.progressError = "";
  } catch (error) {
    note.saving = false;
    note.error = errorMessage(error);
    state.progressError = note.error;
    window.alert(`备注保存失败：${note.error}`);
  }

  render();
}

async function setDayCompleted(dayNumber, completed) {
  state.syncPending = true;

  try {
    const progress = await requestJson(`${PROGRESS_ENDPOINT}/day/${dayNumber}`, {
      method: "PUT",
      body: JSON.stringify({ completed }),
    });
    setProgress(progress);
    state.progressLoaded = true;
    state.progressError = "";
  } catch (error) {
    state.progressError = errorMessage(error);
    window.alert(`进度写入失败：${state.progressError}`);
  } finally {
    state.syncPending = false;
  }
}

function percent(done, total) {
  if (!total) {
    return 0;
  }
  return Math.round((done / total) * 100);
}

function completionForDays(dayNumbers) {
  const set = completedSet();
  const total = dayNumbers.length;
  const done = dayNumbers.filter((number) => set.has(number)).length;
  return { done, total, percent: percent(done, total) };
}

function completionForWeek(week) {
  return completionForDays(week.day_numbers);
}

function completionForPhase(phase) {
  const days = daysByPhase.get(phase.number) || [];
  return completionForDays(days.map((day) => day.number));
}

function nextIncompleteDay(days) {
  return days.find((day) => !isDayCompleted(day.number)) || null;
}

function currentFocusPhaseNumber() {
  const next = nextIncompleteDay(plan.days);
  return next ? next.phase_number : plan.phases.at(-1).number;
}

function scopeDayObjects() {
  if (state.view === "days") {
    return filteredDays();
  }
  if (state.view === "weeks") {
    return filteredWeeks().flatMap((week) => daysByWeek.get(week.number) || []);
  }
  return filteredPhases().flatMap((phase) => daysByPhase.get(phase.number) || []);
}

function uniqueByNumber(items) {
  const map = new Map();
  items.forEach((item) => {
    if (!map.has(item.number)) {
      map.set(item.number, item);
    }
  });
  return [...map.values()];
}

function formatDateTime(iso) {
  try {
    return new Intl.DateTimeFormat("zh-CN", {
      month: "numeric",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(new Date(iso));
  } catch (error) {
    return iso;
  }
}

function renderProgressBar(done, total) {
  const ratio = percent(done, total);
  return `
    <div class="item-progress">
      <div class="progress-line-head">
        <span class="muted">进度</span>
        <span>${done} / ${total}</span>
      </div>
      <div class="progress-track">
        <span class="progress-fill" style="width: ${ratio}%"></span>
      </div>
    </div>
  `;
}

function renderChips(items, className = "") {
  return `
    <div class="chip-row">
      ${items.map((item) => `<span class="chip ${className}">${escapeHtml(item)}</span>`).join("")}
    </div>
  `;
}

function renderList(items, ordered = false) {
  const tag = ordered ? "ol" : "ul";
  return `<${tag}>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</${tag}>`;
}

function renderExecutionSteps(steps) {
  return `
    <div class="guide-step-stack">
      ${steps
        .map(
          (step) => `
            <section class="guide-step">
              <h5>${escapeHtml(step.title)}</h5>
              ${renderList(step.items)}
            </section>
          `
        )
        .join("")}
    </div>
  `;
}

function renderGuideContent(item) {
  return renderSectionBlocks([
    { title: "学习重点", content: renderList(item.learning_focus) },
    { title: "开始前准备", content: renderList(item.preflight) },
    { title: "执行步骤", content: renderExecutionSteps(item.execution_steps) },
    { title: "常见误区", content: renderList(item.pitfalls) },
    { title: "今日交付物", content: renderList(item.deliverable_spec) },
  ]);
}

function renderReferenceList(items) {
  if (!items?.length) {
    return `<div class="empty-state">当前这一天还没有整理参考资料。</div>`;
  }

  return `
    <div class="reference-list">
      ${items
        .map(
          (item) => `
            <a class="reference-card" href="${escapeHtml(item.url)}" target="_blank" rel="noreferrer">
              <div class="reference-card-head">
                <span class="reference-type">${escapeHtml(item.type)}</span>
                <span class="reference-arrow">Open</span>
              </div>
              <h5>${escapeHtml(item.title)}</h5>
              <p>${escapeHtml(item.note)}</p>
              <span class="reference-url">${escapeHtml(item.url)}</span>
            </a>
          `
        )
        .join("")}
      </div>
  `;
}

function noteStatusText(note) {
  if (note.loading) {
    return "正在从本地 SQLite 读取备注...";
  }
  if (note.saving) {
    return "正在把备注写入本地 SQLite...";
  }
  if (note.error) {
    return `备注服务异常：${note.error}`;
  }
  if (noteHasUnsavedChanges(note)) {
    return "有未保存修改，点击“保存备注”后才会写入本地 SQLite。";
  }
  if (note.updatedAt) {
    return `已保存到本地 SQLite · ${formatDateTime(note.updatedAt)}`;
  }
  if (note.loaded) {
    return "还没有备注。这里支持 Markdown，适合记录源码路径、实验结论和问题清单。";
  }
  return "准备读取当日备注...";
}

function noteStatusClass(note) {
  if (note.error) {
    return "is-error";
  }
  if (note.saving || note.loading) {
    return "is-syncing";
  }
  if (noteHasUnsavedChanges(note)) {
    return "is-dirty";
  }
  if (note.updatedAt) {
    return "is-saved";
  }
  return "is-idle";
}

function renderInlineMarkdown(value) {
  let html = escapeHtml(value);
  const codeTokens = [];

  html = html.replace(/`([^`\n]+)`/g, (_, code) => {
    const token = `@@CODE_${codeTokens.length}@@`;
    codeTokens.push(`<code>${code}</code>`);
    return token;
  });

  html = html.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, (_, text, url) => {
    return `<a href="${url}" target="_blank" rel="noreferrer">${text}</a>`;
  });
  html = html.replace(/(\*\*|__)(.*?)\1/g, "<strong>$2</strong>");
  html = html.replace(/(\*|_)(.*?)\1/g, "<em>$2</em>");
  html = html.replace(/~~(.*?)~~/g, "<del>$1</del>");

  codeTokens.forEach((token, index) => {
    html = html.replace(`@@CODE_${index}@@`, token);
  });

  return html;
}

function renderMarkdown(markdown) {
  const normalized = String(markdown ?? "").replace(/\r\n/g, "\n").replace(/\r/g, "\n").trimEnd();
  if (!normalized.trim()) {
    return `<p class="markdown-placeholder">还没有备注。建议记录今天的源码入口、实验命令、关键结论、误区和明天的衔接问题。</p>`;
  }

  const lines = normalized.split("\n");
  const blocks = [];
  let paragraph = [];
  let quote = [];
  let listItems = [];
  let listType = "";
  let codeBlock = [];
  let codeLang = "";
  let inCode = false;

  function flushParagraph() {
    if (!paragraph.length) {
      return;
    }
    blocks.push(`<p>${renderInlineMarkdown(paragraph.join(" "))}</p>`);
    paragraph = [];
  }

  function flushQuote() {
    if (!quote.length) {
      return;
    }
    blocks.push(`<blockquote><p>${quote.map((item) => renderInlineMarkdown(item)).join("<br />")}</p></blockquote>`);
    quote = [];
  }

  function flushList() {
    if (!listItems.length) {
      return;
    }
    const tag = listType === "ol" ? "ol" : "ul";
    blocks.push(`<${tag}>${listItems.map((item) => `<li>${renderInlineMarkdown(item)}</li>`).join("")}</${tag}>`);
    listItems = [];
    listType = "";
  }

  function flushCode() {
    if (!codeBlock.length) {
      return;
    }
    const langClass = codeLang ? ` class="language-${escapeHtml(codeLang)}"` : "";
    blocks.push(`<pre><code${langClass}>${escapeHtml(codeBlock.join("\n"))}</code></pre>`);
    codeBlock = [];
    codeLang = "";
  }

  for (const line of lines) {
    if (inCode) {
      if (line.trim().startsWith("```")) {
        flushCode();
        inCode = false;
      } else {
        codeBlock.push(line);
      }
      continue;
    }

    if (line.trim().startsWith("```")) {
      flushParagraph();
      flushQuote();
      flushList();
      inCode = true;
      codeLang = line.trim().slice(3).trim();
      continue;
    }

    if (!line.trim()) {
      flushParagraph();
      flushQuote();
      flushList();
      continue;
    }

    const headingMatch = line.match(/^(#{1,6})\s+(.*)$/);
    if (headingMatch) {
      flushParagraph();
      flushQuote();
      flushList();
      const level = headingMatch[1].length;
      blocks.push(`<h${level}>${renderInlineMarkdown(headingMatch[2].trim())}</h${level}>`);
      continue;
    }

    if (/^>\s?/.test(line)) {
      flushParagraph();
      flushList();
      quote.push(line.replace(/^>\s?/, ""));
      continue;
    }
    flushQuote();

    const orderedMatch = line.match(/^\d+\.\s+(.*)$/);
    if (orderedMatch) {
      flushParagraph();
      if (listType && listType !== "ol") {
        flushList();
      }
      listType = "ol";
      listItems.push(orderedMatch[1]);
      continue;
    }

    const unorderedMatch = line.match(/^[-*+]\s+(.*)$/);
    if (unorderedMatch) {
      flushParagraph();
      if (listType && listType !== "ul") {
        flushList();
      }
      listType = "ul";
      listItems.push(unorderedMatch[1]);
      continue;
    }

    flushList();

    if (/^([-*_]){3,}$/.test(line.trim())) {
      flushParagraph();
      blocks.push("<hr />");
      continue;
    }

    paragraph.push(line.trim());
  }

  flushParagraph();
  flushQuote();
  flushList();
  if (inCode) {
    flushCode();
  }

  return blocks.join("");
}

function renderDayNoteCard(day) {
  const note = noteState(day.number);

  return `
    <div class="note-shell">
      <div class="note-toolbar">
        <div>
          <h5>写入本地 SQLite 的 Markdown 备注</h5>
          <p>原文保存在本地 Python 服务的 SQLite 里，支持标题、列表、引用、代码块和链接预览。</p>
        </div>
        <div class="note-toolbar-actions">
          <button class="action-button subtle" data-reload-note="${day.number}" ${note.loading || note.saving ? "disabled" : ""}>重新读取</button>
          <button class="action-button accent" data-save-note="${day.number}" ${note.loading || note.saving ? "disabled" : ""}>${note.saving ? "保存中..." : "保存备注"}</button>
        </div>
      </div>

      <div class="note-hint-row">
        <span class="note-hint-chip"># 标题</span>
        <span class="note-hint-chip">- 列表</span>
        <span class="note-hint-chip">&gt; 引用</span>
        <span class="note-hint-chip">\`行内代码\`</span>
        <span class="note-hint-chip">\`\`\`代码块\`\`\`</span>
        <span class="note-hint-chip">[链接](https://...)</span>
      </div>

      <p class="note-status ${noteStatusClass(note)}" data-note-status="${day.number}">${escapeHtml(noteStatusText(note))}</p>

      <div class="note-workbench">
        <div class="note-editor-stack">
          <label class="note-label" for="note-editor-${day.number}">Markdown 编辑区</label>
          <textarea
            id="note-editor-${day.number}"
            class="note-editor"
            data-note-editor="${day.number}"
            placeholder="记录今天的源码路径、实验日志、关键问题、检测点和结论..."
            ${note.loading ? "disabled" : ""}
          >${escapeHtml(note.draft)}</textarea>
        </div>

        <div class="note-preview-card">
          <div class="note-preview-head">
            <strong>预览</strong>
            <span>${note.updatedAt ? `最近保存：${escapeHtml(formatDateTime(note.updatedAt))}` : "尚未保存"}</span>
          </div>
          <div class="markdown-body" data-note-preview="${day.number}">
            ${renderMarkdown(note.draft)}
          </div>
        </div>
      </div>
    </div>
  `;
}

function syncVisibleNoteCard(dayNumber) {
  const note = noteState(dayNumber);
  const status = document.querySelector(`[data-note-status="${dayNumber}"]`);
  if (status) {
    status.className = `note-status ${noteStatusClass(note)}`;
    status.textContent = noteStatusText(note);
  }

  const preview = document.querySelector(`[data-note-preview="${dayNumber}"]`);
  if (preview) {
    preview.innerHTML = renderMarkdown(note.draft);
  }

  const saveButton = document.querySelector(`[data-save-note="${dayNumber}"]`);
  if (saveButton) {
    saveButton.textContent = note.saving ? "保存中..." : "保存备注";
    saveButton.toggleAttribute("disabled", note.loading || note.saving);
  }

  const reloadButton = document.querySelector(`[data-reload-note="${dayNumber}"]`);
  if (reloadButton) {
    reloadButton.toggleAttribute("disabled", note.loading || note.saving);
  }
}

function matchesSearch(parts) {
  if (!state.search) {
    return true;
  }
  return parts.join(" ").toLowerCase().includes(state.search.toLowerCase());
}

function matchesPhase(itemPhaseNumber) {
  return state.phase === "all" || String(itemPhaseNumber) === String(state.phase);
}

function matchesWeek(itemWeekNumber) {
  return state.week === "all" || String(itemWeekNumber) === String(state.week);
}

function filteredDays() {
  return plan.days.filter((day) => {
    return (
      matchesPhase(day.phase_number) &&
      matchesWeek(day.week_number) &&
      matchesSearch([
        day.title,
        day.phase_title,
        day.week_title,
        ...day.tags,
        ...day.tasks,
        ...day.core_questions,
        ...(day.references || []).map((item) => item.title),
      ])
    );
  });
}

function filteredWeeks() {
  return plan.weeks.filter((week) => {
    return (
      matchesPhase(week.phase_number) &&
      matchesWeek(week.number) &&
      matchesSearch([week.title, week.phase_title, week.summary, ...week.focus_points, ...week.output_targets, ...week.tag_highlights])
    );
  });
}

function filteredPhases() {
  return plan.phases.filter((phase) => {
    const containsWeek = state.week === "all" || phase.week_numbers.includes(Number(state.week));
    return (
      matchesPhase(phase.number) &&
      containsWeek &&
      matchesSearch([phase.title, phase.summary, ...phase.summary_points, ...phase.output_targets, ...phase.tag_highlights])
    );
  });
}

function currentItems() {
  if (state.view === "weeks") {
    return filteredWeeks();
  }
  if (state.view === "phases") {
    return filteredPhases();
  }
  return filteredDays();
}

function activeKeyByView() {
  return state.view === "weeks" ? "activeWeek" : state.view === "phases" ? "activePhase" : "activeDay";
}

function ensureActiveVisible(items) {
  const key = activeKeyByView();
  const activeNumber = state[key];
  if (!items.some((item) => item.number === activeNumber)) {
    state[key] = items.length ? items[0].number : null;
  }
}

function activeItem() {
  if (state.view === "weeks") {
    return weekMap.get(state.activeWeek) || null;
  }
  if (state.view === "phases") {
    return phaseMap.get(state.activePhase) || null;
  }
  return dayMap.get(state.activeDay) || null;
}

function renderStats() {
  const overall = completionForDays(plan.days.map((day) => day.number));
  const nextDay = nextIncompleteDay(plan.days) || plan.days.at(-1);

  els.statCompleted.textContent = String(overall.done);
  els.statCompletedSub.textContent = `${overall.done} / ${overall.total}`;
  els.statRemaining.textContent = String(overall.total - overall.done);
  els.statRate.textContent = `${overall.percent}%`;
  if (state.progressError) {
    els.statRateSub.textContent = "本地服务未连接";
  } else if (!state.progressLoaded) {
    els.statRateSub.textContent = "正在同步本地进度";
  } else {
    els.statRateSub.textContent = overall.done === overall.total ? "全部完成" : `还有 ${overall.total - overall.done} 天未完成`;
  }
  els.statNextDay.textContent = `Day ${nextDay.number}`;
  els.statNextTitle.textContent = nextDay.title;
  els.meterCaption.textContent = `${overall.done} / ${overall.total}`;
  els.overallProgressFill.style.width = `${overall.percent}%`;

  els.phaseProgressList.innerHTML = plan.phases
    .map((phase) => {
      const result = completionForPhase(phase);
      return `
        <button class="phase-progress-button ${state.view === "phases" && state.activePhase === phase.number ? "is-active" : ""}" data-open-phase="${phase.number}">
          <div class="inline-between">
            <strong>Phase ${phase.number}</strong>
            <span>${result.percent}%</span>
          </div>
          <span>${escapeHtml(phase.title)}</span>
          <div class="progress-track">
            <span class="progress-fill" style="width: ${result.percent}%"></span>
          </div>
        </button>
      `;
    })
    .join("");
}

function renderViewTabs() {
  const tabs = [
    { value: "days", label: "按天推进" },
    { value: "weeks", label: "按周复盘" },
    { value: "phases", label: "按阶段统筹" },
  ];

  els.viewTabs.innerHTML = tabs
    .map(
      (tab) => `
        <button class="view-tab ${state.view === tab.value ? "is-active" : ""}" data-set-view="${tab.value}">
          ${tab.label}
        </button>
      `
    )
    .join("");
}

function renderPhaseFilters() {
  const items = [{ number: "all", title: "全部阶段" }, ...plan.phases];
  els.phaseFilters.innerHTML = items
    .map(
      (item) => `
        <button class="filter-chip ${String(state.phase) === String(item.number) ? "is-active" : ""}" data-set-phase="${item.number}">
          ${item.number === "all" ? "全部阶段" : `Phase ${item.number}`}
        </button>
      `
    )
    .join("");
}

function renderWeekOptions() {
  const availableWeeks = plan.weeks.filter((week) => state.phase === "all" || String(week.phase_number) === String(state.phase));
  els.weekSelect.innerHTML = ['<option value="all">全部周次</option>']
    .concat(
      availableWeeks.map(
        (week) => `<option value="${week.number}" ${String(state.week) === String(week.number) ? "selected" : ""}>Week ${week.number} · ${escapeHtml(week.title)}</option>`
      )
    )
    .join("");
}

function renderQuickSummary() {
  const scopedDays = uniqueByNumber(scopeDayObjects());
  const completion = completionForDays(scopedDays.map((day) => day.number));
  const nextInScope = nextIncompleteDay(scopedDays);
  const syncHint = state.progressError
    ? `本地进度服务未连接：${state.progressError}`
    : state.progressLoaded
      ? "当前打卡已写入本地 SQLite。"
      : "正在从本地 SQLite 服务加载进度...";
  const active = activeItem();
  const activeLabel =
    state.view === "days"
      ? active
        ? `Day ${active.number}`
        : "无"
      : state.view === "weeks"
        ? active
          ? `Week ${active.number}`
          : "无"
        : active
          ? `Phase ${active.number}`
          : "无";

  els.scopeProgress.textContent = `${completion.percent}%`;
  els.quickSummary.innerHTML = `
    <div class="scope-line">
      <div class="progress-line-head">
        <strong>当前范围进度</strong>
        <span>${completion.done} / ${completion.total}</span>
      </div>
      <div class="progress-track">
        <span class="progress-fill" style="width: ${completion.percent}%"></span>
      </div>
    </div>
    <p class="detail-copy">当前浏览：${escapeHtml(activeLabel)}。${nextInScope ? `下一个未完成任务是 Day ${nextInScope.number} · ${escapeHtml(nextInScope.title)}。` : "当前范围已全部完成。"} </p>
    <p class="detail-copy">${escapeHtml(syncHint)}</p>
  `;
}

function renderRecentCompleted() {
  const items = Object.entries(state.progress.completedAt)
    .map(([dayNumber, completedAt]) => ({
      day: dayMap.get(Number(dayNumber)),
      completedAt,
    }))
    .filter((item) => item.day)
    .sort((left, right) => new Date(right.completedAt) - new Date(left.completedAt))
    .slice(0, 6);

  els.recentCount.textContent = String(items.length);

  if (!items.length) {
    const message = state.progressError
      ? `本地进度服务未连接。请先运行 python3 server.py，再通过浏览器访问 http://127.0.0.1:8000`
      : state.progressLoaded
        ? "还没有打卡记录。完成任意一天后，这里会显示最近进度。"
        : "正在从本地 SQLite 服务读取打卡记录...";
    els.recentCompleted.innerHTML = `<div class="empty-state">${escapeHtml(message)}</div>`;
    return;
  }

  els.recentCompleted.innerHTML = `
    <div class="recent-stack">
      ${items
        .map(
          ({ day, completedAt }) => `
            <button class="recent-item" data-open-day="${day.number}">
              <strong>Day ${day.number} · ${escapeHtml(day.title)}</strong>
              <span>${escapeHtml(formatDateTime(completedAt))}</span>
            </button>
          `
        )
        .join("")}
    </div>
  `;
}

function renderListPanel(items) {
  if (state.view === "weeks") {
    els.listTitle.textContent = "按周复盘";
    els.listSubtitle.textContent = "优先看周主线、输出目标和周内完成率。";
  } else if (state.view === "phases") {
    els.listTitle.textContent = "按阶段统筹";
    els.listSubtitle.textContent = "用阶段视角检查最终产出、周结构和整体推进。";
  } else {
    els.listTitle.textContent = "按天推进";
    els.listSubtitle.textContent = "点击任意一天查看详细学习思路和打卡状态。";
  }

  els.resultCount.textContent = `${items.length}`;

  if (!items.length) {
    els.itemList.innerHTML = `<div class="empty-state">没有匹配内容。可以减少关键词，或切回“全部阶段 / 全部周次”。</div>`;
    return;
  }

  if (state.view === "weeks") {
    els.itemList.innerHTML = items
      .map((week) => {
        const result = completionForWeek(week);
        return `
          <button class="list-item ${state.activeWeek === week.number ? "is-active" : ""}" data-open-week="${week.number}">
            <div class="item-head">
              <span class="item-prefix">Week ${week.number}</span>
              <span class="status-pill ${result.done === result.total ? "is-done" : "is-pending"}">${result.percent}%</span>
            </div>
            <h4 class="item-title">${escapeHtml(week.title)}</h4>
            <p class="item-summary">${escapeHtml(week.summary)}</p>
            <div class="item-meta">
              <span class="chip">Phase ${week.phase_number}</span>
              <span class="chip">Day ${week.start_day}-${week.end_day}</span>
              ${week.tag_highlights.slice(0, 2).map((tag) => `<span class="chip is-accent">${escapeHtml(tag)}</span>`).join("")}
            </div>
            ${renderProgressBar(result.done, result.total)}
          </button>
        `;
      })
      .join("");
    return;
  }

  if (state.view === "phases") {
    els.itemList.innerHTML = items
      .map((phase) => {
        const result = completionForPhase(phase);
        return `
          <button class="list-item ${state.activePhase === phase.number ? "is-active" : ""}" data-open-phase="${phase.number}">
            <div class="item-head">
              <span class="item-prefix">Phase ${phase.number}</span>
              <span class="status-pill ${result.done === result.total ? "is-done" : "is-pending"}">${result.percent}%</span>
            </div>
            <h4 class="item-title">${escapeHtml(phase.title)}</h4>
            <p class="item-summary">${escapeHtml(phase.summary)}</p>
            <div class="item-meta">
              <span class="chip">Week ${escapeHtml(phase.week_range)}</span>
              <span class="chip">Day ${phase.start_day}-${phase.end_day}</span>
              ${phase.tag_highlights.slice(0, 2).map((tag) => `<span class="chip is-accent">${escapeHtml(tag)}</span>`).join("")}
            </div>
            ${renderProgressBar(result.done, result.total)}
          </button>
        `;
      })
      .join("");
    return;
  }

  els.itemList.innerHTML = items
    .map((day) => {
      const done = isDayCompleted(day.number);
      const completedAt = state.progress.completedAt[day.number];
      return `
        <button class="list-item ${state.activeDay === day.number ? "is-active" : ""}" data-open-day="${day.number}">
          <div class="item-head">
            <span class="item-prefix">Day ${day.number}</span>
            <span class="status-pill ${done ? "is-done" : "is-pending"}">${done ? "已完成" : "未完成"}</span>
          </div>
          <h4 class="item-title">${escapeHtml(day.title)}</h4>
          <p class="item-summary">Phase ${day.phase_number} · Week ${day.week_number} · ${escapeHtml(day.week_title)}</p>
          <div class="item-meta">
            <span class="chip">${escapeHtml(day.mode)}</span>
            ${day.tags.filter((tag) => !GENERIC_MODES.has(tag)).slice(0, 2).map((tag) => `<span class="chip is-accent">${escapeHtml(tag)}</span>`).join("")}
          </div>
          <div class="item-progress">
            <div class="progress-line-head">
              <span class="muted">${done ? "最近完成" : "阶段定位"}</span>
              <span>${done && completedAt ? escapeHtml(formatDateTime(completedAt)) : `P${day.phase_number} / W${day.week_number}`}</span>
            </div>
          </div>
        </button>
      `;
    })
    .join("");
}

function detailHeaderActions(actions) {
  return `<div class="detail-actions">${actions.join("")}</div>`;
}

function detailLinks(links) {
  return `<div class="detail-links">${links.join("")}</div>`;
}

function openDetailSection(sectionKey) {
  state.detailSection = sectionKey;
  render();
}

function renderSectionBlocks(items) {
  return `
    <div class="detail-section-stack">
      ${items
        .map(
          (item) => `
            <section class="detail-subsection">
              <h4>${escapeHtml(item.title)}</h4>
              ${item.content}
            </section>
          `
        )
        .join("")}
    </div>
  `;
}

function renderDetailDeck(sections) {
  const availableSections = sections.filter(Boolean);
  if (!availableSections.length) {
    return `<div class="empty-state">当前卡片没有可展示的内容。</div>`;
  }

  let activeIndex = availableSections.findIndex((section) => section.key === state.detailSection);
  if (activeIndex === -1) {
    activeIndex = 0;
    state.detailSection = availableSections[0].key;
  }

  const activeSection = availableSections[activeIndex];
  const prevDisabled = activeIndex === 0;
  const nextDisabled = activeIndex === availableSections.length - 1;

  return `
    <section class="detail-deck">
      <div class="detail-deck-head">
        <div class="detail-section-tabs">
          ${availableSections
            .map(
              (section, index) => `
                <button class="detail-section-tab ${section.key === activeSection.key ? "is-active" : ""}" data-set-detail-section="${section.key}">
                  <span>${index + 1}</span>
                  ${escapeHtml(section.title)}
                </button>
              `
            )
            .join("")}
        </div>
        <span class="detail-section-count">第 ${activeIndex + 1} / ${availableSections.length} 页</span>
      </div>

      <article class="detail-card detail-focus-card">
        <div class="detail-focus-head">
          <div>
            <span class="detail-eyebrow">Focused Card</span>
            <h3>${escapeHtml(activeSection.title)}</h3>
          </div>
          <span class="mini-badge">${activeIndex + 1}/${availableSections.length}</span>
        </div>
        ${activeSection.description ? `<p class="detail-copy">${escapeHtml(activeSection.description)}</p>` : ""}
        ${activeSection.content}
      </article>

      <div class="detail-deck-nav">
        <button class="action-button subtle" data-step-detail-section="-1" ${prevDisabled ? "disabled" : ""}>上一张</button>
        <button class="action-button ghost" data-step-detail-section="1" ${nextDisabled ? "disabled" : ""}>下一张</button>
      </div>
    </section>
  `;
}

function currentDetailSections() {
  const item = activeItem();
  if (!item) {
    return [];
  }

  if (state.view === "weeks") {
    const phase = phaseMap.get(item.phase_number);
    return [
      {
        key: "week-focus",
        title: "本周主线",
        description: "聚焦这一周最该啃透的主线问题。",
        content: renderList(item.focus_points),
      },
      {
        key: "week-checkpoints",
        title: "验收重点",
        description: "用这些检查项判断本周是否真的闭环。",
        content: renderList(item.checkpoints),
      },
      {
        key: "week-practice",
        title: "动手与验证",
        description: "实验、图谱和验证动作应该在这一页完成。",
        content: renderList(item.practice_points),
      },
      {
        key: "week-output",
        title: "输出目标",
        description: `这部分最终会汇入 Phase ${phase.number} 的阶段沉淀。`,
        content: renderList(item.output_targets),
      },
      {
        key: "week-days",
        title: "周内日程",
        description: "按天跳转，不再把周内所有卡片同时摊开。",
        content: `
          <ul class="detail-link-list">
            ${item.day_links
              .map((dayLink) => {
                const done = isDayCompleted(dayLink.number);
                return `<li><button class="link-chip" data-open-day="${dayLink.number}">Day ${dayLink.number} · ${escapeHtml(dayLink.title)} · ${escapeHtml(dayLink.mode)} · ${done ? "已完成" : "未完成"}</button></li>`;
              })
              .join("")}
          </ul>
        `,
      },
    ];
  }

  if (state.view === "phases") {
    return [
      {
        key: "phase-goals",
        title: "阶段目标",
        description: "先确认这一阶段到底要形成什么能力结构。",
        content: renderList(item.summary_points),
      },
      {
        key: "phase-checkpoints",
        title: "阶段验收",
        description: "这些问题应该能在阶段末直接回答清楚。",
        content: renderList(item.checkpoints),
      },
      {
        key: "phase-practice",
        title: "阶段实践重点",
        description: "这一页只看练习与验证，不混别的卡片。",
        content: renderList(item.practice_points),
      },
      {
        key: "phase-output",
        title: "阶段产出",
        description: "这一页只看最终输出，适合做归档检查。",
        content: renderList(item.output_targets),
      },
      {
        key: "phase-weeks",
        title: "周结构",
        description: "通过周导航切入，而不是把所有阶段卡片堆到一个页里。",
        content: `
          <ul class="detail-link-list">
            ${item.week_links
              .map((weekLink) => {
                const result = completionForWeek(weekMap.get(weekLink.number));
                return `<li><button class="link-chip" data-open-week="${weekLink.number}">Week ${weekLink.number} · ${escapeHtml(weekLink.title)} · Day ${weekLink.start_day}-${weekLink.end_day} · ${result.percent}%</button></li>`;
              })
              .join("")}
          </ul>
        `,
      },
    ];
  }

  return [
    {
      key: "day-learning-focus",
      title: "学习重点",
      description: "先看这张卡，明确今天最该盯住的主线、边界和蓝队视角。",
      content: renderList(item.learning_focus),
    },
    {
      key: "day-note",
      title: "当日备注",
      description: "这里记录你自己的源码路径、实验日志、问题清单和结论，支持 Markdown 并写入本地 SQLite。",
      content: renderDayNoteCard(item),
    },
    {
      key: "day-objectives",
      title: "今日目标",
      description: "先确认这一天的输出目标，再开始啃技术细节。",
      content: renderList(item.objectives),
    },
    {
      key: "day-questions",
      title: "核心问题",
      description: "这组问题是当天复盘时必须能回答清楚的。",
      content: renderList(item.core_questions),
    },
    {
      key: "day-tasks",
      title: "PDF 原始任务",
      description: "原始路线里的任务拆解集中放在这里。",
      content: renderList(item.tasks),
    },
    {
      key: "day-study-path",
      title: "学习思路",
      description: "按顺序推进，不再和其他卡片同屏竞争注意力。",
      content: renderList(item.study_path, true),
    },
    {
      key: "day-outline",
      title: "详细大纲",
      description: "把视角、资料、动手和输出压在同一张聚焦卡内。",
      content: renderSectionBlocks([
        { title: "学习视角", content: renderList(item.outline.mindset) },
        { title: "资料抓手", content: renderList(item.outline.materials) },
        { title: "动手验证", content: renderList(item.outline.practice) },
        { title: "输出沉淀", content: renderList(item.outline.output) },
      ]),
    },
    {
      key: "day-guide",
      title: "执行指南",
      description: "这张卡只回答一件事：今天具体应该怎么学、怎么做、怎么收尾。",
      content: renderGuideContent(item),
    },
    {
      key: "day-time-plan",
      title: "时间分配建议",
      description: "只看时间切分，避免和别的卡片混在一起。",
      content: renderList(item.time_plan),
    },
    {
      key: "day-acceptance",
      title: "验收标准",
      description: "学完后用这一张卡判断自己是否达标。",
      content: renderList(item.acceptance),
    },
    {
      key: "day-phase-output",
      title: "阶段终局产出",
      description: "这一天最终服务于哪些阶段级产物，这里单独看。",
      content: renderList(item.phase_deliverables),
    },
    {
      key: "day-references",
      title: "参考资料",
      description: "优先从官方文档、源码入口和论文看起，读完后把关键结论补回今日笔记。",
      content: renderReferenceList(item.references),
    },
  ];
}

function stepDetailSection(step) {
  const sections = currentDetailSections();
  if (!sections.length) {
    return;
  }

  let activeIndex = sections.findIndex((section) => section.key === state.detailSection);
  if (activeIndex === -1) {
    activeIndex = 0;
  }

  const nextIndex = Math.min(sections.length - 1, Math.max(0, activeIndex + step));
  state.detailSection = sections[nextIndex].key;
  render();
}

function renderDayDetail(day) {
  const week = weekMap.get(day.week_number);
  const phase = phaseMap.get(day.phase_number);
  const weekProgress = completionForWeek(week);
  const phaseProgress = completionForPhase(phase);
  const done = isDayCompleted(day.number);
  const prevDay = dayMap.get(day.number - 1) || null;
  const nextDay = dayMap.get(day.number + 1) || null;
  const note = noteState(day.number);
  const noteSummary = note.loading
    ? "备注读取中"
    : noteHasUnsavedChanges(note)
      ? "备注未保存"
      : note.updatedAt
        ? `备注已保存 · ${formatDateTime(note.updatedAt)}`
        : "还没有备注";

  return `
    <section class="detail-shell">
      <section class="detail-header">
        <article class="detail-card">
          <span class="detail-eyebrow">Day ${day.number} · Phase ${day.phase_number} / Week ${day.week_number}</span>
          <h2 class="detail-title">${escapeHtml(day.title)}</h2>
          <p class="detail-copy">这一天建议先确认它在系统里的位置，再拆原理链路，最后用命令、源码、图谱或实验把理解固定下来。</p>
          ${renderChips([day.mode, ...day.tags.filter((tag) => !GENERIC_MODES.has(tag)).slice(0, 4)])}
          ${detailHeaderActions([
            `<button class="action-button ${done ? "subtle" : "accent"}" data-toggle-day="${day.number}">${done ? "取消完成" : "标记完成"}</button>`,
            `<button class="action-button subtle" data-open-detail-section="day-note">当日备注</button>`,
            `<button class="action-button ghost" data-open-week="${day.week_number}">查看 Week ${day.week_number}</button>`,
            `<button class="action-button ghost" data-open-phase="${day.phase_number}">查看 Phase ${day.phase_number}</button>`,
          ])}
          ${detailLinks([
            `<a class="link-chip" href="./${escapeHtml(day.folder)}/README.md">打开 Markdown</a>`,
            prevDay ? `<button class="link-chip" data-open-day="${prevDay.number}">上一天</button>` : "",
            nextDay ? `<button class="link-chip" data-open-day="${nextDay.number}">下一天</button>` : "",
          ])}
        </article>

        <aside class="detail-card">
          <div class="detail-stack">
            <div class="scope-line">
              <div class="progress-line-head">
                <strong>Week ${week.number} 完成率</strong>
                <span>${weekProgress.done} / ${weekProgress.total}</span>
              </div>
              <div class="progress-track">
                <span class="progress-fill" style="width: ${weekProgress.percent}%"></span>
              </div>
            </div>
            <div class="scope-line">
              <div class="progress-line-head">
                <strong>Phase ${phase.number} 完成率</strong>
                <span>${phaseProgress.done} / ${phaseProgress.total}</span>
              </div>
              <div class="progress-track">
                <span class="progress-fill" style="width: ${phaseProgress.percent}%"></span>
              </div>
            </div>
            <div class="scope-line">
              <div class="progress-line-head">
                <strong>明日衔接</strong>
                <span>${nextDay ? `Day ${nextDay.number}` : "已到终点"}</span>
              </div>
              <p class="detail-copy">${escapeHtml(day.next_step)}</p>
            </div>
            <div class="scope-line">
              <div class="progress-line-head">
                <strong>备注状态</strong>
                <span>${escapeHtml(noteSummary)}</span>
              </div>
              <button class="link-chip" data-open-detail-section="day-note">打开备注卡片</button>
            </div>
          </div>
        </aside>
      </section>

      ${renderDetailDeck(currentDetailSections())}
    </section>
  `;
}

function renderWeekDetail(week) {
  const phase = phaseMap.get(week.phase_number);
  const result = completionForWeek(week);
  const firstIncomplete = nextIncompleteDay(daysByWeek.get(week.number) || []);

  return `
    <section class="detail-shell">
      <section class="detail-header">
        <article class="detail-card">
          <span class="detail-eyebrow">Week ${week.number} · Phase ${week.phase_number}</span>
          <h2 class="detail-title">${escapeHtml(week.title)}</h2>
          <p class="detail-copy">${escapeHtml(week.summary)} 这一层最适合拿来做周复盘、周图谱和周输出检查。</p>
          ${renderChips(week.tag_highlights.length ? week.tag_highlights : [phase.title])}
          ${detailHeaderActions([
            firstIncomplete
              ? `<button class="action-button accent" data-open-day="${firstIncomplete.number}">跳到下一个未完成日</button>`
              : `<button class="action-button subtle" data-open-day="${week.start_day}">重看本周第一天</button>`,
            `<button class="action-button ghost" data-open-phase="${week.phase_number}">查看 Phase ${week.phase_number}</button>`,
          ])}
          ${detailLinks([
            `<a class="link-chip" href="./${escapeHtml(week.folder)}/README.md">打开 Week Markdown</a>`,
            `<button class="link-chip" data-open-day="${week.start_day}">打开 Day ${week.start_day}</button>`,
            `<button class="link-chip" data-open-day="${week.end_day}">打开 Day ${week.end_day}</button>`,
          ])}
        </article>

        <aside class="detail-card">
          <div class="scope-line">
            <div class="progress-line-head">
              <strong>本周完成率</strong>
              <span>${result.done} / ${result.total}</span>
            </div>
            <div class="progress-track">
              <span class="progress-fill" style="width: ${result.percent}%"></span>
            </div>
          </div>
          <div class="scope-line">
            <div class="progress-line-head">
              <strong>阶段位置</strong>
              <span>Day ${week.start_day}-${week.end_day}</span>
            </div>
            <p class="detail-copy">属于 Phase ${phase.number} · ${escapeHtml(phase.title)}，建议周末用它检查阶段主线是否已经闭环。</p>
          </div>
        </aside>
      </section>

      ${renderDetailDeck(currentDetailSections())}
    </section>
  `;
}

function renderPhaseDetail(phase) {
  const result = completionForPhase(phase);
  const phaseDays = daysByPhase.get(phase.number) || [];
  const firstIncomplete = nextIncompleteDay(phaseDays);

  return `
    <section class="detail-shell">
      <section class="detail-header">
        <article class="detail-card">
          <span class="detail-eyebrow">Phase ${phase.number} · Week ${escapeHtml(phase.week_range)}</span>
          <h2 class="detail-title">${escapeHtml(phase.title)}</h2>
          <p class="detail-copy">${escapeHtml(phase.summary)} 这是最适合拿来检查阶段目标、最终产出和周结构闭环的视角。</p>
          ${renderChips(phase.tag_highlights.length ? phase.tag_highlights : [phase.title])}
          ${detailHeaderActions([
            firstIncomplete
              ? `<button class="action-button accent" data-open-day="${firstIncomplete.number}">跳到当前阶段未完成日</button>`
              : `<button class="action-button subtle" data-open-week="${phase.week_links[0].number}">重看第一周</button>`,
          ])}
          ${detailLinks([
            `<a class="link-chip" href="./${escapeHtml(phase.folder)}/README.md">打开 Phase Markdown</a>`,
            ...phase.week_links.map((weekLink) => `<button class="link-chip" data-open-week="${weekLink.number}">Week ${weekLink.number}</button>`),
          ])}
        </article>

        <aside class="detail-card">
          <div class="scope-line">
            <div class="progress-line-head">
              <strong>阶段完成率</strong>
              <span>${result.done} / ${result.total}</span>
            </div>
            <div class="progress-track">
              <span class="progress-fill" style="width: ${result.percent}%"></span>
            </div>
          </div>
          <div class="scope-line">
            <div class="progress-line-head">
              <strong>覆盖范围</strong>
              <span>Day ${phase.start_day}-${phase.end_day}</span>
            </div>
            <p class="detail-copy">共 ${phase.days_count} 天、${phase.weeks_count} 周。建议在阶段末把图、表、脚本、代码和长文笔记全部归档。</p>
          </div>
        </aside>
      </section>

      ${renderDetailDeck(currentDetailSections())}
    </section>
  `;
}

function renderDetail() {
  const item = activeItem();
  if (!item) {
    els.detail.innerHTML = `<div class="empty-state">当前范围没有可展示的内容。</div>`;
    return;
  }

  if (state.view === "weeks") {
    els.detail.innerHTML = renderWeekDetail(item);
    return;
  }

  if (state.view === "phases") {
    els.detail.innerHTML = renderPhaseDetail(item);
    return;
  }

  const note = noteState(item.number);
  if (!note.loaded && !note.loading && !state.progressError) {
    void loadDayNote(item.number);
  }

  els.detail.innerHTML = renderDayDetail(item);
}

function revealDay(dayNumber) {
  const day = dayMap.get(Number(dayNumber));
  if (!day) {
    return;
  }
  state.screen = "workspace";
  state.view = "days";
  state.phase = String(day.phase_number);
  state.week = String(day.week_number);
  state.activeDay = day.number;
  state.detailSection = "day-learning-focus";
  renderWeekOptions();
  render();
  void loadDayNote(day.number);
}

function revealWeek(weekNumber) {
  const week = weekMap.get(Number(weekNumber));
  if (!week) {
    return;
  }
  state.screen = "workspace";
  state.view = "weeks";
  state.phase = String(week.phase_number);
  state.week = "all";
  state.activeWeek = week.number;
  state.detailSection = "";
  renderWeekOptions();
  render();
}

function revealPhase(phaseNumber) {
  const phase = phaseMap.get(Number(phaseNumber));
  if (!phase) {
    return;
  }
  state.screen = "workspace";
  state.view = "phases";
  state.phase = String(phase.number);
  state.week = "all";
  state.activePhase = phase.number;
  state.detailSection = "";
  renderWeekOptions();
  render();
}

function continueLearning() {
  const scoped = uniqueByNumber(scopeDayObjects());
  const target = nextIncompleteDay(scoped) || nextIncompleteDay(plan.days) || plan.days.at(-1);
  if (target) {
    revealDay(target.number);
  }
}

async function resetProgress() {
  if (!window.confirm("确认清空本地 SQLite 中的学习打卡记录？")) {
    return;
  }

  state.syncPending = true;

  try {
    const progress = await requestJson(`${PROGRESS_ENDPOINT}/reset`, {
      method: "POST",
    });
    setProgress(progress);
    state.progressLoaded = true;
    state.progressError = "";
  } catch (error) {
    state.progressError = errorMessage(error);
    window.alert(`进度清空失败：${state.progressError}`);
  } finally {
    state.syncPending = false;
  }
}

function render() {
  const items = currentItems();
  ensureActiveVisible(items);
  renderScreenState();
  renderViewTabs();
  renderPhaseFilters();
  renderWeekOptions();
  renderStats();
  renderQuickSummary();
  renderRecentCompleted();
  renderListPanel(items);
  renderDetail();
  renderServiceOverlay();
}

document.addEventListener("click", async (event) => {
  const screenButton = event.target.closest("[data-set-screen]");
  if (screenButton) {
    state.screen = screenButton.dataset.setScreen;
    render();
    return;
  }

  const viewButton = event.target.closest("[data-set-view]");
  if (viewButton) {
    state.view = viewButton.dataset.setView;
    state.detailSection = "";
    render();
    return;
  }

  const phaseButton = event.target.closest("[data-set-phase]");
  if (phaseButton) {
    state.phase = phaseButton.dataset.setPhase;
    state.week = "all";
    state.detailSection = "";
    renderWeekOptions();
    render();
    return;
  }

  const detailSectionButton = event.target.closest("[data-set-detail-section]");
  if (detailSectionButton) {
    state.detailSection = detailSectionButton.dataset.setDetailSection;
    render();
    return;
  }

  const openDetailSectionButton = event.target.closest("[data-open-detail-section]");
  if (openDetailSectionButton) {
    openDetailSection(openDetailSectionButton.dataset.openDetailSection);
    return;
  }

  const detailStepButton = event.target.closest("[data-step-detail-section]");
  if (detailStepButton) {
    if (detailStepButton.hasAttribute("disabled")) {
      return;
    }
    stepDetailSection(Number(detailStepButton.dataset.stepDetailSection));
    return;
  }

  const openDay = event.target.closest("[data-open-day]");
  if (openDay) {
    revealDay(openDay.dataset.openDay);
    return;
  }

  const openWeek = event.target.closest("[data-open-week]");
  if (openWeek) {
    revealWeek(openWeek.dataset.openWeek);
    return;
  }

  const openPhase = event.target.closest("[data-open-phase]");
  if (openPhase) {
    revealPhase(openPhase.dataset.openPhase);
    return;
  }

  const toggleDay = event.target.closest("[data-toggle-day]");
  if (toggleDay) {
    if (state.syncPending) {
      return;
    }
    const dayNumber = Number(toggleDay.dataset.toggleDay);
    await setDayCompleted(dayNumber, !isDayCompleted(dayNumber));
    render();
    return;
  }

  const saveNoteButton = event.target.closest("[data-save-note]");
  if (saveNoteButton) {
    const dayNumber = Number(saveNoteButton.dataset.saveNote);
    const note = noteState(dayNumber);
    if (note.loading || note.saving) {
      return;
    }
    await saveDayNote(dayNumber);
    return;
  }

  const reloadNoteButton = event.target.closest("[data-reload-note]");
  if (reloadNoteButton) {
    const dayNumber = Number(reloadNoteButton.dataset.reloadNote);
    const note = noteState(dayNumber);
    if (note.loading || note.saving) {
      return;
    }
    if (noteHasUnsavedChanges(note) && !window.confirm("当前备注有未保存修改，确认重新从 SQLite 读取并覆盖编辑区吗？")) {
      return;
    }
    await loadDayNote(dayNumber, { force: true });
    return;
  }

  if (event.target.closest("[data-continue-button]")) {
    continueLearning();
    return;
  }

  if (event.target.closest("[data-reset-progress]")) {
    if (state.syncPending) {
      return;
    }
    await resetProgress();
    render();
    return;
  }

  if (event.target.closest("[data-open-current-phase]")) {
    revealPhase(currentFocusPhaseNumber());
    return;
  }

  if (event.target.closest("[data-retry-service]")) {
    initializeApp({ silent: true });
  }
});

els.searchInput.addEventListener("input", (event) => {
  state.search = event.target.value.trim();
  render();
});

document.addEventListener("input", (event) => {
  const noteEditor = event.target.closest("[data-note-editor]");
  if (!noteEditor) {
    return;
  }

  const dayNumber = Number(noteEditor.dataset.noteEditor);
  const note = noteState(dayNumber);
  note.draft = noteEditor.value;
  note.error = "";
  syncVisibleNoteCard(dayNumber);
});

els.weekSelect.addEventListener("change", (event) => {
  state.week = event.target.value;
  state.detailSection = "";
  render();
});

async function initializeApp(options = {}) {
  const silent = Boolean(options.silent);

  if (!silent) {
    render();
  }

  if (window.location.protocol === "file:") {
    state.progressLoaded = true;
    state.progressError = "当前页面是 file:// 打开，无法连接本地进度服务。请运行 python3 server.py";
    render();
    return;
  }

  try {
    await loadProgressFromServer();
  } catch (error) {
    state.progressLoaded = true;
    state.progressError = errorMessage(error);
    if (!silent) {
      console.error(error);
    }
  }

  render();
}

initializeApp();
