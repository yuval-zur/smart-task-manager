const statusText = document.getElementById("status");

function showStatus(text, isError = false) {
  statusText.textContent = text;
  statusText.classList.toggle("error", isError);
}

const todayDate = document.getElementById("today-date");
todayDate.textContent = new Date().toLocaleDateString("he-IL", {
  weekday: "long",
  day: "numeric",
  month: "long",
});