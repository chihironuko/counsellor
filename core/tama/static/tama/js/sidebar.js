(function () {
  const sidebar = document.getElementById("sidebar");
  const toggleBtn = document.getElementById("toggleSidebar");
  const groups = Array.from(document.querySelectorAll("#sidebar .menu-group"));

  const closeAllGroups = () => {
    groups.forEach((group) => {
      group.classList.remove("open");
      const header = group.querySelector(".accordion-toggle");
      if (header) {
        header.setAttribute("aria-expanded", "false");
      }
    });
  };

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      const isOpen = sidebar.classList.toggle("open");
      if (!isOpen) {
        closeAllGroups();
      }
    });
  }

  if (sidebar) {
    sidebar.addEventListener("mouseenter", () => sidebar.classList.add("open"));
    sidebar.addEventListener("mouseleave", () => {
      sidebar.classList.remove("open");
      closeAllGroups();
    });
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
