(() => {
  const grid = document.getElementById("cheat-grid");
  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll(".cheat-card"));
  const searchInput = document.getElementById("cheat-search");
  const clearButton = document.getElementById("search-clear");
  const readyOnly = document.getElementById("ready-only");
  const resultCount = document.getElementById("result-count");
  const emptyState = document.getElementById("empty-state");
  const resetButton = document.getElementById("reset-filters");
  const filterButtons = Array.from(document.querySelectorAll("[data-filter]"));
  const total = cards.length;
  let activeCategory = "all";

  const liveRegion = document.createElement("div");
  liveRegion.className = "sr-only";
  liveRegion.setAttribute("aria-live", "polite");
  liveRegion.setAttribute("aria-atomic", "true");
  document.body.appendChild(liveRegion);

  function track(eventName) {
    try {
      if (typeof window.clarity === "function") window.clarity("event", eventName);
    } catch (_) {
      // Analytics must never block the lookup.
    }
  }

  function searchTokens() {
    return searchInput.value
      .toLowerCase()
      .split(/\s+/)
      .map((token) => token.trim())
      .filter(Boolean);
  }

  function applyFilters(options = {}) {
    const tokens = searchTokens();
    const onlyReady = readyOnly.checked;
    let visible = 0;

    cards.forEach((card) => {
      const haystack = card.dataset.search || "";
      const matchesCategory = activeCategory === "all" || card.dataset.category === activeCategory;
      const matchesReady = !onlyReady || card.dataset.hasCode === "true";
      const matchesSearch = tokens.every((token) => haystack.includes(token));
      const show = matchesCategory && matchesReady && matchesSearch;
      card.hidden = !show;
      if (show) visible += 1;
    });

    const isDefaultView = activeCategory === "all" && !onlyReady && tokens.length === 0;
    resultCount.textContent = isDefaultView
      ? `Showing all ${total} cheats`
      : `Showing ${visible} of ${total} cheats`;
    emptyState.hidden = visible !== 0;
    grid.hidden = visible === 0;
    clearButton.hidden = searchInput.value.length === 0;

    if (options.announce) {
      liveRegion.textContent = visible === 0
        ? "No cheats match the current filters."
        : `${visible} of ${total} cheats shown.`;
    }
  }

  function setCategory(category) {
    activeCategory = category;
    filterButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.filter === category));
    });
  }

  searchInput.addEventListener("input", () => applyFilters({ announce: false }));
  searchInput.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && searchInput.value) {
      searchInput.value = "";
      applyFilters({ announce: false });
      searchInput.focus();
    }
  });

  clearButton.addEventListener("click", () => {
    searchInput.value = "";
    applyFilters({ announce: false });
    searchInput.focus();
  });

  readyOnly.addEventListener("change", () => {
    applyFilters({ announce: true });
    track("filter_confirmed_codes");
  });

  filterButtons.forEach((button) => {
    button.addEventListener("click", () => {
      setCategory(button.dataset.filter);
      applyFilters({ announce: true });
      track("filter_cheat_category");
    });
  });

  resetButton.addEventListener("click", () => {
    searchInput.value = "";
    readyOnly.checked = false;
    setCategory("all");
    applyFilters({ announce: true });
    searchInput.focus();
  });

  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (_) {
        // Some browsers deny the async clipboard; use the selection fallback.
      }
    }

    const helper = document.createElement("textarea");
    helper.value = text;
    helper.setAttribute("readonly", "");
    helper.setAttribute("aria-hidden", "true");
    helper.style.position = "fixed";
    helper.style.top = "0";
    helper.style.left = "-9999px";
    helper.style.opacity = "0";
    document.body.appendChild(helper);
    helper.focus();
    helper.select();
    helper.setSelectionRange(0, text.length);

    let succeeded = false;
    try {
      succeeded = document.execCommand("copy");
    } catch (_) {
      succeeded = false;
    }
    helper.remove();
    return succeeded;
  }

  const resetTimers = new WeakMap();

  grid.addEventListener("click", async (event) => {
    const button = event.target.closest(".copy-btn");
    if (!button) return;

    const code = button.dataset.code;
    const name = button.dataset.codeName;
    const label = button.querySelector(".copy-label");
    if (!code || !label) return;

    const copied = await copyText(code);
    if (resetTimers.has(button)) window.clearTimeout(resetTimers.get(button));

    if (copied) {
      button.classList.add("copied");
      label.textContent = "Copied";
      liveRegion.textContent = `Copied the D-pad sequence for ${name}.`;
      track("copy_cheat_code");
    } else {
      button.classList.remove("copied");
      label.textContent = "Copy failed";
      liveRegion.textContent = `The browser could not copy the code for ${name}. Select the arrows and copy them manually.`;
    }

    const timer = window.setTimeout(() => {
      button.classList.remove("copied");
      label.textContent = "Copy code";
      resetTimers.delete(button);
    }, 1800);
    resetTimers.set(button, timer);
  });

  applyFilters();
})();
