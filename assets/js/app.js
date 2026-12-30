/* PlayBox Neon — Instant Search, Category Filters & Reading Progress */

(function () {
  "use strict";

  // Reading progress bar on game blog pages
  const progressFill = document.getElementById("reading-progress-fill");
  if (progressFill) {
    const updateProgress = () => {
      const doc = document.documentElement;
      const scrollTop = doc.scrollTop || document.body.scrollTop;
      const scrollHeight = doc.scrollHeight - doc.clientHeight;
      const pct = scrollHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / scrollHeight) * 100)) : 0;
      progressFill.style.width = pct.toFixed(1) + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
  }

  // Homepage grid, live search & category filter logic
  const grid = document.getElementById("games-grid");
  if (!grid || !Array.isArray(window.POSTS)) return;

  const searchInput = document.getElementById("search-input");
  const clearBtn = document.getElementById("search-clear");
  const chipsContainer = document.getElementById("category-chips");
  const resultCount = document.getElementById("result-count");
  const emptyState = document.getElementById("empty-state");
  const emptyQuery = document.getElementById("empty-query");

  const params = new URLSearchParams(window.location.search);
  const directPost = (params.get("post") || params.get("game") || "").trim().toLowerCase();

  // Support legacy ?post=<slug> or ?game=<slug> links directly to the SEO blog page
  if (directPost) {
    const found = window.POSTS.find(
      (p) => p.slug.toLowerCase() === directPost || p.title.toLowerCase() === directPost
    );
    if (found) {
      window.location.replace("games/" + found.slug + ".html");
      return;
    }
  }

  let activeCategory = (params.get("category") || "All").trim();
  const initialQuery = (params.get("q") || "").trim();
  if (searchInput && initialQuery) searchInput.value = initialQuery;

  // Build unique category chips in a curated order
  const preferredOrder = ["All", "Action", "Sports", "Open World", "Story", "Racing"];
  const foundCats = new Set(["All"]);
  window.POSTS.forEach((p) => {
    (p.categories || []).forEach((c) => foundCats.add(c));
  });
  const categories = preferredOrder.filter((c) => foundCats.has(c));
  foundCats.forEach((c) => {
    if (!categories.includes(c)) categories.push(c);
  });

  if (chipsContainer) {
    chipsContainer.innerHTML = categories
      .map(
        (cat) =>
          `<button type="button" class="chip${
            cat.toLowerCase() === activeCategory.toLowerCase() ? " active" : ""
          }" data-cat="${escapeAttr(cat)}">${escapeHtml(cat)}</button>`
      )
      .join("");

    chipsContainer.addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      activeCategory = btn.dataset.cat;
      chipsContainer.querySelectorAll(".chip").forEach((el) => {
        el.classList.toggle("active", el === btn);
      });
      render();
    });
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function escapeAttr(str) {
    return escapeHtml(str);
  }

  function formatDate(iso) {
    if (!iso) return "";
    const d = new Date(iso + "T00:00:00");
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  }

  function matches(post, query, category) {
    if (category && category !== "All") {
      const hasCat = (post.categories || []).some((c) => c.toLowerCase() === category.toLowerCase());
      if (!hasCat) return false;
    }
    if (!query) return true;
    const haystack = [
      post.title,
      post.slug,
      post.teaser,
      post.specs && post.specs.genre,
      post.specs && post.specs.developer,
      (post.categories || []).join(" "),
      (post.tags || []).join(" "),
      (post.keywords || []).join(" ")
    ]
      .filter(Boolean)
      .join(" ")
      .toLowerCase();
    return query
      .split(/\s+/)
      .filter(Boolean)
      .every((term) => haystack.includes(term));
  }

  function render() {
    const q = searchInput ? searchInput.value.trim().toLowerCase() : "";
    if (clearBtn) clearBtn.classList.toggle("visible", q.length > 0);

    const filtered = window.POSTS.filter((p) => matches(p, q, activeCategory));

    if (resultCount) {
      resultCount.textContent =
        filtered.length === 1 ? "1 game" : `${filtered.length} games`;
    }

    if (filtered.length === 0) {
      grid.innerHTML = "";
      if (emptyState) emptyState.classList.add("visible");
      if (emptyQuery) emptyQuery.textContent = q ? `"${searchInput.value.trim()}"` : "this category";
      return;
    }

    if (emptyState) emptyState.classList.remove("visible");

    grid.innerHTML = filtered
      .map((p) => {
        const primaryCat = (p.categories && p.categories[0]) || "Game";
        const tagsHtml = (p.tags || [])
          .slice(0, 2)
          .map((t) => `<span class="tag-pill">${escapeHtml(t)}</span>`)
          .join("");
        const sizeLabel = (p.specs && p.specs.size) || "";
        return `
          <a class="game-card" href="games/${escapeAttr(p.slug)}.html">
            <div class="game-card__media">
              <img src="${escapeAttr(p.banner)}" alt="${escapeAttr(p.title)} banner" loading="lazy" width="1200" height="675" />
              <span class="game-card__badge">${escapeHtml(primaryCat)}</span>
            </div>
            <div class="game-card__body">
              <div class="game-card__meta">
                <span>${escapeHtml(formatDate(p.date))}</span>
                <span class="game-card__size">${escapeHtml(sizeLabel)}</span>
              </div>
              <h2 class="game-card__title">${escapeHtml(p.title)}</h2>
              <p class="game-card__desc">${escapeHtml(p.teaser)}</p>
              <div class="game-card__footer">
                <div class="card-tags">${tagsHtml}</div>
                <span class="read-more">Read Guide &rarr;</span>
              </div>
            </div>
          </a>`;
      })
      .join("");
  }

  if (searchInput) {
    searchInput.addEventListener("input", render);
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      searchInput.value = "";
      searchInput.focus();
      render();
    });
  }

  render();
})();
