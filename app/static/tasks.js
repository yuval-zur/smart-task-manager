const daysContainer = document.getElementById("days");
const dateFilter = document.getElementById("date-filter");

const CATEGORY_CLASSES = {
  "לימודים": "studies",
  "עבודה": "work",
  "בית": "home",
};

// המצב הנוכחי של הסינון
const filters = { when: "all", status: "all", category: "all" };

let tasks = [];

// ---------- עבודה עם תאריכים (כטקסט "2026-12-03") ----------

function formatDate(date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function parseDate(text) {
  const [year, month, day] = text.split("-").map(Number);
  return new Date(year, month - 1, day);
}

function addDays(text, days) {
  const date = parseDate(text);
  date.setDate(date.getDate() + days);
  return formatDate(date);
}

function todayString() {
  return formatDate(new Date());
}

// שבת הקרובה (getDay: ראשון = 0, שבת = 6)
function endOfWeek(text) {
  return addDays(text, 6 - parseDate(text).getDay());
}

// ---------- סינון ומיון ----------

function matchesWhen(task, today) {
  const when = filters.when;

  if (when === "all") return true;
  if (when === "none") return !task.due_date;
  if (!task.due_date) return false;

  if (when === "today") return task.due_date === today;
  if (when === "tomorrow") return task.due_date === addDays(today, 1);
  if (when === "week") {
    return task.due_date >= today && task.due_date <= endOfWeek(today);
  }
  if (when === "overdue") return task.due_date < today && !task.done;
  if (when === "date") return task.due_date === dateFilter.value;
  return true;
}

function matchesFilters(task, today) {
  if (filters.status === "open" && task.done) return false;
  if (filters.status === "done" && !task.done) return false;
  if (filters.category !== "all" && task.category !== filters.category) {
    return false;
  }
  return matchesWhen(task, today);
}

// לפי תאריך, אחר כך לפי שעה; בלי תאריך או בלי שעה, בסוף
function compareTasks(a, b) {
  if (a.due_date !== b.due_date) {
    if (!a.due_date) return 1;
    if (!b.due_date) return -1;
    return a.due_date < b.due_date ? -1 : 1;
  }
  if (a.due_time !== b.due_time) {
    if (!a.due_time) return 1;
    if (!b.due_time) return -1;
    return a.due_time < b.due_time ? -1 : 1;
  }
  return a.id - b.id;
}

function groupByDay(sortedTasks) {
  const groups = new Map();
  for (const task of sortedTasks) {
    const key = task.due_date || "";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(task);
  }
  return groups;
}

function dayHeading(dateText, today) {
  if (!dateText) return { title: "ללא תאריך", subtitle: "" };

  const date = parseDate(dateText);
  const weekday = date.toLocaleDateString("he-IL", { weekday: "long" });
  const dayMonth = date.toLocaleDateString("he-IL", { day: "numeric", month: "long" });

  if (dateText === today) return { title: "היום", subtitle: `${weekday}, ${dayMonth}` };
  if (dateText === addDays(today, 1)) return { title: "מחר", subtitle: `${weekday}, ${dayMonth}` };
  return { title: dayMonth, subtitle: weekday };
}

// ---------- בניית הדף ----------

function makeChip(text, extraClass) {
  const chip = document.createElement("span");
  chip.className = "chip " + extraClass;
  chip.textContent = text;
  return chip;
}

function createTaskItem(task) {
  const item = document.createElement("li");
  item.className = "task";
  if (task.done) item.classList.add("done");

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.checked = task.done;
  checkbox.setAttribute(
    "aria-label",
    task.done ? "סמן כלא בוצעה" : "סמן כבוצעה"
  );
  checkbox.addEventListener("change", () => toggleDone(task));

  const title = document.createElement("div");
  title.className = "task-title";
  title.textContent = task.title;

  const chips = document.createElement("div");
  chips.className = "chips";
  if (task.due_time) chips.append(makeChip(task.due_time.slice(0, 5), "chip-time"));
  chips.append(makeChip(task.category, "chip-" + CATEGORY_CLASSES[task.category]));

  const body = document.createElement("div");
  body.className = "task-body";
  body.append(title, chips);

  const deleteButton = document.createElement("button");
  deleteButton.className = "delete-button";
  deleteButton.textContent = "מחק";
  deleteButton.addEventListener("click", () => deleteTask(task));

  item.append(checkbox, body, deleteButton);
  return item;
}

function renderTasks() {
  const today = todayString();
  const visible = tasks
    .filter((task) => matchesFilters(task, today))
    .sort(compareTasks);

  if (tasks.length === 0) {
    showStatus("אין משימות עדיין");
  } else if (visible.length === 0) {
    showStatus("אין משימות שמתאימות לסינון");
  } else {
    showStatus("");
  }

  daysContainer.replaceChildren();

  for (const [dateText, dayTasks] of groupByDay(visible)) {
    const heading = dayHeading(dateText, today);

    const title = document.createElement("h2");
    title.textContent = heading.title;

    const subtitle = document.createElement("span");
    subtitle.className = "day-subtitle";
    subtitle.textContent = heading.subtitle;

    const header = document.createElement("div");
    header.className = "day-header";
    header.append(title, subtitle);

    const list = document.createElement("ul");
    list.className = "task-list";
    for (const task of dayTasks) {
      list.append(createTaskItem(task));
    }

    const section = document.createElement("section");
    section.className = "day";
    section.append(header, list);
    daysContainer.append(section);
  }
}

// ---------- מול השרת ----------

// שולחת בקשה ומחזירה true אם הצליחה, false אם נכשלה (גם אם אין חיבור)
async function sendRequest(url, options) {
  try {
    const response = await apiFetch(url, options);
    return response.ok;
  } catch {
    return false;
  }
}

async function loadTasks() {
  showStatus("טוען...");

  let loaded = true;
  try {
    const response = await apiFetch("/tasks");
    if (!response.ok) throw new Error("status " + response.status);
    tasks = await response.json();
  } catch {
    loaded = false;
  }

  renderTasks();
  if (!loaded) {
    showStatus("לא הצלחתי לטעון את המשימות. בדוק שהשרת רץ ונסה שוב.", true);
  }
}

async function toggleDone(task) {
  const ok = await sendRequest(`/tasks/${task.id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ done: !task.done }),
  });

  await loadTasks();
  if (!ok) showStatus("לא הצלחתי לעדכן את המשימה", true);
}

async function deleteTask(task) {
  if (!confirm(`למחוק את "${task.title}"?`)) return;

  const ok = await sendRequest(`/tasks/${task.id}`, { method: "DELETE" });

  await loadTasks();
  if (!ok) showStatus("לא הצלחתי למחוק את המשימה", true);
}

// ---------- לחצני הסינון ----------

function setPressed(name, value) {
  const group = document.querySelector(`[data-filter="${name}"]`);
  for (const pill of group.querySelectorAll(".pill")) {
    pill.setAttribute("aria-pressed", String(pill.dataset.value === value));
  }
}

for (const group of document.querySelectorAll(".filter-group")) {
  const name = group.dataset.filter;

  for (const pill of group.querySelectorAll(".pill")) {
    pill.addEventListener("click", () => {
      filters[name] = pill.dataset.value;
      if (name === "when") dateFilter.value = "";
      setPressed(name, filters[name]);
      renderTasks();
    });
  }
}

dateFilter.addEventListener("change", () => {
  filters.when = dateFilter.value ? "date" : "all";
  setPressed("when", filters.when);
  renderTasks();
});

loadTasks();