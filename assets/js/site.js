// Shared behaviour for every page: mobile menu, view filter on the home page.
(function () {
  document.documentElement.classList.add("js");

  var toggle = document.getElementById("navToggle");
  var links = document.getElementById("navLinks");
  if (toggle && links) {
    toggle.addEventListener("click", function () {
      var open = links.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    links.addEventListener("click", function (e) {
      if (e.target.tagName === "A") { links.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); }
    });
  }

  // Five views: choosing a view shows its panel and filters the project list.
  var tabs = Array.prototype.slice.call(document.querySelectorAll("[data-view-tab]"));
  var panels = Array.prototype.slice.call(document.querySelectorAll("[data-view-panel]"));
  var rows = Array.prototype.slice.call(document.querySelectorAll("[data-views]"));
  var filters = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var status = document.getElementById("filterStatus");

  function filterProjects(view) {
    var shown = 0;
    rows.forEach(function (r) {
      var ok = view === "all" || (" " + r.getAttribute("data-views") + " ").indexOf(" " + view + " ") !== -1;
      r.hidden = !ok;
      if (ok) shown++;
    });
    filters.forEach(function (f) { f.setAttribute("aria-pressed", String(f.getAttribute("data-filter") === view)); });
    if (status) status.textContent = view === "all" ? "Showing all " + shown + " items." : "Showing " + shown + " items for this view.";
  }

  function showView(view, scroll) {
    tabs.forEach(function (t) { t.setAttribute("aria-pressed", String(t.getAttribute("data-view-tab") === view)); });
    panels.forEach(function (p) { p.hidden = p.getAttribute("data-view-panel") !== view; });
    filterProjects(view);
  }

  if (tabs.length) {
    tabs.forEach(function (t) {
      t.addEventListener("click", function () { showView(t.getAttribute("data-view-tab")); });
    });
    showView(tabs[0].getAttribute("data-view-tab"));
    filterProjects("all");
  }
  filters.forEach(function (f) {
    f.addEventListener("click", function () { filterProjects(f.getAttribute("data-filter")); });
  });
  document.querySelectorAll("[data-show-projects]").forEach(function (b) {
    b.addEventListener("click", function () {
      filterProjects(b.getAttribute("data-show-projects"));
      var list = document.getElementById("projects");
      if (list) list.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
})();
