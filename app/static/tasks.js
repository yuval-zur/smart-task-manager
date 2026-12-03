const taskList = document.getElementById("task-list");
const statusText = document.getElementById("status");

const doneFilter = document.getElementById("done-filter");
const categoryFilter = document.getElementById("category-filter");

const CATEGORY_CLASSES = {
  "לימודים": "studies",
  "עבודה": "work",
  "בית": "home",
};

let tasks = [];

function matchesFilters(task) {
  if (doneFilter.value === "open" && task.done) return false;
  if (doneFilter.value === "done" && !task.done) return false;
  if (categoryFilter.value !== "all" && task.category !== categoryFilter.value) {
    return false;
  }
  return true;
}

function makeChip(text, extraClass) {
  const chip = document.createElement("span");
  chip.className = "chip " + extraClass;
  chip.textContent = text;
  return chip;
}

function renderTasks() {
  const visible = tasks.filter(matchesFilters);

  if (tasks.length === 0) {
    statusText.textContent = "אין משימות עדיין";
  } else if (visible.length === 0) {
    statusText.textContent = "אין משימות שמתאימות לסינון";
  } else {
    statusText.textContent = "";
  }

  taskList.replaceChildren();

  for (const task of visible) {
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
    if (task.due_date) chips.append(makeChip(task.due_date, "chip-time"));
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
    taskList.appendChild(item);
  }
}

async function loadTasks() {
  statusText.textContent = "טוען...";

  const response = await fetch("/tasks");
  tasks = await response.json();

  renderTasks();
}

async function toggleDone(task) {
  const response = await fetch(`/tasks/${task.id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ done: !task.done }),
  });

  await loadTasks();
  if (!response.ok) {
    statusText.textContent = "לא הצלחתי לעדכן את המשימה";
  }
}

async function deleteTask(task) {
  if (!confirm(`למחוק את "${task.title}"?`)) return;

  const response = await fetch(`/tasks/${task.id}`, { method: "DELETE" });

  await loadTasks();
  if (!response.ok) {
    statusText.textContent = "לא הצלחתי למחוק את המשימה";
  }
}

doneFilter.addEventListener("change", renderTasks);
categoryFilter.addEventListener("change", renderTasks);

loadTasks();