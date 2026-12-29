(function () {
  function applyFilter(hub, filter, updateHash) {
    var pills = hub.querySelectorAll(".notes-pill");
    var rows = hub.querySelectorAll(".notes-hub-row");
    var valid = false;

    pills.forEach(function (pill) {
      if (pill.dataset.filter === filter) valid = true;
    });
    if (!valid) filter = "all";

    pills.forEach(function (pill) {
      var active = pill.dataset.filter === filter;
      pill.classList.toggle("is-active", active);
      pill.setAttribute("aria-selected", active ? "true" : "false");
    });

    var seenFirst = false;
    rows.forEach(function (row) {
      var cats = (row.dataset.cats || "").split(/\s+/).filter(Boolean);
      var visible = filter === "all" || cats.indexOf(filter) !== -1;
      row.hidden = !visible;
      row.classList.toggle("is-first-visible", visible && !seenFirst);
      if (visible) seenFirst = true;
    });

    if (updateHash && window.history && window.history.replaceState) {
      var target = filter === "all" ? window.location.pathname + window.location.search : "#" + filter;
      window.history.replaceState(null, "", target);
    }
  }

  function syncFromHash() {
    var hub = document.querySelector(".notes-hub");
    if (!hub) return;
    var hash = (window.location.hash || "").replace(/^#/, "");
    applyFilter(hub, hash || "all", false);
  }

  document.addEventListener("click", function (event) {
    var pill = event.target.closest(".notes-pill");
    if (!pill) return;
    var hub = pill.closest(".notes-hub");
    if (!hub) return;
    event.preventDefault();
    applyFilter(hub, pill.dataset.filter || "all", true);
  });

  window.addEventListener("hashchange", syncFromHash);

  if (typeof document$ !== "undefined" && document$.subscribe) {
    document$.subscribe(syncFromHash);
  } else {
    document.addEventListener("DOMContentLoaded", syncFromHash);
  }
})();
