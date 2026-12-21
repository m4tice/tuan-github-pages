(function () {
  // Theme toggle
  var themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var current = document.documentElement.getAttribute("data-theme") || "light";
      var next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("portfolio-theme", next);
    });
  }

  // Mobile navigation toggle
  var navToggle = document.getElementById("nav-toggle");
  var siteNav = document.getElementById("site-nav");
  if (navToggle && siteNav) {
    navToggle.addEventListener("click", function () {
      var isOpen = siteNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
    siteNav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        siteNav.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Project catalog filtering & search
  var grid = document.getElementById("catalog-grid");
  var searchInput = document.getElementById("project-search");
  var emptyState = document.getElementById("catalog-empty");
  var pills = document.querySelectorAll(".filter-pill");

  if (grid && pills.length) {
    var activeCategory = "all";
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".catalog-card"));

    function applyFilters() {
      var query = searchInput ? searchInput.value.trim().toLowerCase() : "";
      var visibleCount = 0;

      cards.forEach(function (card) {
        var cat = card.getAttribute("data-category") || "";
        var hay = card.getAttribute("data-search") || "";
        var matchesCat = activeCategory === "all" || cat === activeCategory;
        var matchesQuery = !query || hay.indexOf(query) !== -1;
        var show = matchesCat && matchesQuery;
        card.classList.toggle("hidden", !show);
        if (show) visibleCount += 1;
      });

      if (emptyState) {
        emptyState.classList.toggle("hidden", visibleCount > 0);
      }
    }

    pills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        pills.forEach(function (p) {
          p.classList.remove("active");
        });
        pill.classList.add("active");
        activeCategory = pill.getAttribute("data-category") || "all";
        applyFilters();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", applyFilters);
    }
  }
})();
