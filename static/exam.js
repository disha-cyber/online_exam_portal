document.addEventListener("visibilitychange", function () {
  if (document.hidden) {
    alert("Tab switch detected. Exam auto-submitted.");
    window.location.href = "/result";
  }
});
