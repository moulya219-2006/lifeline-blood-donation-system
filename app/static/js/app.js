document.addEventListener("DOMContentLoaded", function () {
  if (!window.dashboardData || typeof Chart === "undefined") return;
  const d = window.dashboardData;
  const palette = ["#c72c4b", "#e77c91", "#f2b8c3", "#7b91aa", "#d8a44b", "#77a895", "#9c83b8", "#566477"];
  const blood = document.getElementById("bloodChart");
  if (blood) new Chart(blood, {
    type: "doughnut",
    data: { labels: d.groups, datasets: [{ data: d.groupValues, backgroundColor: palette, borderWidth: 0, hoverOffset: 5 }] },
    options: { maintainAspectRatio: false, cutout: "68%", plugins: { legend: { position: "right", labels: { usePointStyle: true, boxWidth: 8, padding: 15, font: { family: "DM Sans" } } } } }
  });
  const donations = document.getElementById("donationChart");
  if (donations) new Chart(donations, {
    type: "line",
    data: { labels: d.months, datasets: [{ label: "Donations", data: d.monthValues, borderColor: "#c72c4b", backgroundColor: "rgba(199,44,75,.10)", fill: true, tension: .35, pointRadius: 4, pointBackgroundColor: "#c72c4b" }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: "#f0f0f3" } }, x: { grid: { display: false } } } }
  });
});
