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

let sessionPromise = null;

function startSession() {
  sessionPromise = fetch("/demo/session", { method: "POST" }).catch(() => null);
  return sessionPromise;
}

async function apiFetch(url, options) {
  await sessionPromise;

  let response = await fetch(url, options);
  if (response.status === 401) {
    await startSession();
    response = await fetch(url, options);
  }
  return response;
}

startSession();