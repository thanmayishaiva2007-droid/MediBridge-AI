const toggle = document.getElementById("menuToggle");
const sidebar = document.getElementById("sidebar");
if (toggle && sidebar) toggle.addEventListener("click", () => sidebar.classList.toggle("open"));
const dateLabel = document.getElementById("todayLabel");
if (dateLabel) dateLabel.textContent = new Intl.DateTimeFormat("en-IN",{day:"2-digit",month:"short",year:"numeric"}).format(new Date());
document.querySelectorAll(".nav-link").forEach(link => {
  link.addEventListener("click", () => { if (sidebar) sidebar.classList.remove("open"); });
});
