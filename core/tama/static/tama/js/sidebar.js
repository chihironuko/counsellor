(function () {
  const sidebar = document.getElementById("sidebar");
  const toggleBtn = document.getElementById("toggleSidebar");
  const groups = Array.from(document.querySelectorAll("#sidebar .menu-group"));
  const bodyEl = document.body;

  const closeAllGroups = () => {
    groups.forEach((group) => {
      group.classList.remove("open");
      const header = group.querySelector(".accordion-toggle");
      if (header) {
        header.setAttribute("aria-expanded", "false");
      }
    });
  };

  const setSidebarOpen = (shouldOpen) => {
    if (!sidebar) {
      return;
    }

    if (shouldOpen) {
      sidebar.classList.add("open");
      bodyEl.classList.add("sidebar-expanded");
      return;
    }

    sidebar.classList.remove("open");
    bodyEl.classList.remove("sidebar-expanded");
    closeAllGroups();
  };

  if (sidebar && sidebar.classList.contains("open")) {
    bodyEl.classList.add("sidebar-expanded");
  }

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      setSidebarOpen(!sidebar.classList.contains("open"));
    });
  }

  if (sidebar) {
    sidebar.addEventListener("mouseenter", () => setSidebarOpen(true));
    sidebar.addEventListener("mouseleave", () => setSidebarOpen(false));
  }

  groups.forEach((group) => {
    const header = group.querySelector(".accordion-toggle");
    if (!header) {
      return;
    }

    header.addEventListener("click", () => {
      const isOpen = group.classList.contains("open");
      closeAllGroups();
      if (!isOpen) {
        group.classList.add("open");
        header.setAttribute("aria-expanded", "true");
      }
    });
  });
})();
