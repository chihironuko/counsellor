// Sidebar toggle and accordion logic
(function () {
  const sidebar = document.getElementById('sidebar');
  const toggleBtn = document.getElementById('toggleSidebar');

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });
  }

  // Open sidebar on hover and close on mouse leave
  if (sidebar) {
    sidebar.addEventListener('mouseenter', () => {
      sidebar.classList.add('open');
    });
    sidebar.addEventListener('mouseleave', () => {
      sidebar.classList.remove('open');
    });
  }

  // Accordion: single-open behavior
  const groups = Array.from(document.querySelectorAll('#sidebar .menu-group'));
  groups.forEach((group) => {
    const header = group.querySelector('.accordion-toggle');
    if (!header) return;
    header.addEventListener('click', () => {
      const isOpen = group.classList.contains('open');
      groups.forEach((g) => g.classList.remove('open'));
      if (!isOpen) group.classList.add('open');
    });
  });
})();
