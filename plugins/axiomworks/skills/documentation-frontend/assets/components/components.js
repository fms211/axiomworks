/* AxiomWorks docs components. Classic script for both file URLs and static sites. */
(() => {
  "use strict";
  const mounts = new WeakMap();

  function matrix(root, signal, onChange) {
    const controls = root.querySelector("[data-aw-controls]");
    const selects = [...root.querySelectorAll("select[data-aw-filter]")];
    const rows = [...root.querySelectorAll("tbody tr")];
    const count = root.querySelector("[data-aw-count]");
    const reset = root.querySelector("[data-aw-reset]");
    const empty = root.querySelector("[data-aw-empty]");

    for (const select of selects) {
      const field = select.dataset.awFilter;
      const options = new Set(rows.map(row => row.dataset[field]).filter(Boolean));
      for (const value of options) select.add(new Option(value, value));
      select.addEventListener("change", () => {
        const state = new Map(selects.map(item => [item.dataset.awFilter, item.value]));
        onChange(state);
      }, { signal });
    }
    reset.addEventListener("click", () => {
      onChange(new Map());
      selects[0]?.focus();
    }, { signal });
    controls.hidden = false;

    function refresh(state) {
      for (const select of selects) {
        select.value = state.get(select.dataset.awFilter) || "";
      }
      let visible = 0;
      for (const row of rows) {
        row.hidden = selects.some(select => select.value && row.dataset[select.dataset.awFilter] !== select.value);
        if (!row.hidden) visible += 1;
      }
      count.textContent = visible + " / " + rows.length;
      reset.disabled = !selects.some(select => select.value);
      empty.hidden = visible !== 0;
    }

    function destroy() {
      refresh(new Map());
      controls.hidden = true;
      for (const select of selects) select.options.length = 1;
    }
    return { refresh, destroy };
  }

  function setupCopy(example, signal) {
    const button = example.querySelector("[data-aw-copy]");
    const command = example.querySelector("[data-aw-command]");
    const status = example.querySelector("[data-aw-status]");
    const english = example.closest("[lang]")?.lang.startsWith("en");
    button.hidden = false;
    button.addEventListener("click", async () => {
      const text = command.textContent;
      status.textContent = "";
      try {
        await navigator.clipboard.writeText(text);
        if (signal.aborted) return;
        status.textContent = english ? "Command copied." : "命令已复制。";
      } catch {
        if (signal.aborted || example.closest("[hidden]")) return;
        const selection = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(command);
        selection?.removeAllRanges();
        selection?.addRange(range);
        status.textContent = english ?
          "Clipboard unavailable. Copy the selected command manually." :
          "剪贴板不可用，请手动复制选中的命令。";
      }
    }, { signal });
    return () => {
      button.hidden = true;
      status.textContent = "";
    };
  }

  function navigation(root, signal) {
    const pages = [...root.querySelectorAll("[data-aw-locale]")];
    const sections = [...root.querySelectorAll("[data-aw-section][id]")];
    const switches = [...root.querySelectorAll("[data-aw-language]")];
    const labels = [...root.querySelectorAll("[data-aw-text]")];
    const slots = new Map(pages.map(page => [
      page.dataset.awLocale,
      new Map([...page.querySelectorAll("[data-aw-section][id]")].map(section => [section.dataset.awSection, section])),
    ]));
    const jumps = [...root.querySelectorAll("[data-aw-jump]")];
    let currentPage;
    let currentSection;

    function syncLinks(section) {
      currentSection = section;
      const key = section.dataset.awSection;
      for (const link of switches) {
        const language = link.dataset.awLanguage;
        const counterpart = slots.get(language)?.get(key);
        link.hidden = !counterpart;
        if (counterpart) link.setAttribute("href", "#" + counterpart.id);
        if (language === currentPage.dataset.awLocale) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
      }
      for (const link of jumps) {
        if (link.hash === "#" + section.id) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    }

    function applyLocation() {
      const fragment = location.hash.slice(1);
      const target = sections.find(section => section.id === fragment);
      if (!target && fragment && currentPage) return;
      const section = target || sections[0];
      currentPage = section.closest("[data-aw-locale]");
      for (const page of pages) page.hidden = page !== currentPage;
      for (const label of labels) label.hidden = label.dataset.awText !== currentPage.dataset.awLocale;
      syncLinks(section);
      if (target) {
        // The destination can be hidden when the browser first handles its fragment.
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: "start" });
      }
    }

    function followReader() {
      const top = root.querySelector(".aw-top")?.getBoundingClientRect().bottom || 0;
      const position = currentSection.getBoundingClientRect().top;
      if (position >= top && position < window.innerHeight) return;
      const candidates = [...slots.get(currentPage.dataset.awLocale).values()];
      const visible = candidates.find(item => item.parentElement.getBoundingClientRect().bottom > top + 32);
      if (visible && visible !== currentSection) syncLinks(visible);
    }

    const initialLinks = switches.map(link => link.getAttribute("href"));
    window.addEventListener("hashchange", applyLocation, { signal });
    window.addEventListener("scroll", followReader, { passive: true, signal });
    applyLocation();
    return () => {
      for (const element of [...pages, ...labels, ...switches]) element.hidden = false;
      for (const link of [...switches, ...jumps]) link.removeAttribute("aria-current");
      switches.forEach((link, i) => link.setAttribute("href", initialLinks[i]));
    };
  }

  function mount(root) {
    if (mounts.has(root)) return mounts.get(root);
    const controller = new AbortController();
    const { signal } = controller;
    const cleanup = [];
    const matrices = [];
    const applyFilters = state => matrices.forEach(item => item.refresh(state));
    for (const element of root.querySelectorAll("[data-aw-matrix]")) {
      const instance = matrix(element, signal, applyFilters);
      matrices.push(instance);
      cleanup.push(instance.destroy);
    }
    applyFilters(new Map());
    for (const example of root.querySelectorAll("[data-aw-example]")) {
      cleanup.push(setupCopy(example, signal));
    }
    if (root.querySelector("[data-aw-locale] [data-aw-section][id]")) {
      cleanup.push(navigation(root, signal));
    }
    function destroy() {
      if (signal.aborted) return;
      controller.abort();
      cleanup.forEach(dispose => dispose());
      mounts.delete(root);
    }
    mounts.set(root, destroy);
    return destroy;
  }

  window.AxiomDocs = { mount };
  document.querySelectorAll("[data-aw-docs]").forEach(mount);
})();
