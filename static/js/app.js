// Sidebar toggle (mobile) + auto-dismiss flash messages
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("[data-sidebar-toggle]").forEach(function (el) {
    el.addEventListener("click", function () { document.body.classList.toggle("sidebar-open"); });
  });
  document.querySelectorAll(".sidebar-backdrop").forEach(function (el) {
    el.addEventListener("click", function () { document.body.classList.remove("sidebar-open"); });
  });
  setTimeout(function () {
    document.querySelectorAll(".alert.auto-dismiss").forEach(function (el) {
      el.style.transition = "opacity .5s"; el.style.opacity = 0;
      setTimeout(function () { el.remove(); }, 600);
    });
  }, 6000);
  // Submit filter forms as soon as a filter dropdown changes
  document.querySelectorAll("form[data-autosubmit] select").forEach(function (s) {
    s.addEventListener("change", function () { s.form.submit(); });
  });
});
