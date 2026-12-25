const statusText = document.getElementById("status");
const demoBanner = document.getElementById("demo-banner");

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

async function showBannerForGuests(response) {
  try {
    const data = await response.json();
    if (data.guest && demoBanner) demoBanner.hidden = false;
  } catch (error) {
    console.error("תשובת ההתחברות לא תקינה:", error);
  }
}

function startSession() {
  sessionPromise = fetch("/demo/session", { method: "POST" })
    .then(showBannerForGuests)
    .catch(() => null);
  return sessionPromise;
}

async function errorText(response, fallback) {
  if (response.status !== 409 && response.status !== 429) return fallback;
  try {
    const data = await response.json();
    if (typeof data.detail === "string") return data.detail;
  } catch (error) {
    console.error("תשובת שגיאה לא תקינה:", error);
  }
  return fallback;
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