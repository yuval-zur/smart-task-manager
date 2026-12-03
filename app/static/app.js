const taskList = document.getElementById("task-list");
const statusText = document.getElementById("status");

const form = document.getElementById("task-form");
const titleInput = document.getElementById("title-input");
const dateInput = document.getElementById("date-input");
const categorySelect = document.getElementById("category-select");

const aiForm = document.getElementById("ai-form");
const aiInput = document.getElementById("ai-input");
const aiButton = document.getElementById("ai-button");

const doneFilter = document.getElementById("done-filter");
const categoryFilter = document.getElementById("category-filter");

let tasks = [];

function formatTask(task) {
  const parts = [task.title];
  if (task.due_date) parts.push(task.due_date);
  if (task.due_time) parts.push(task.due_time.slice(0, 5));
  parts.push(task.category);
  return parts.join(" | ");
}

function matchesFilters(task) {
  if (doneFilter.value === "open" && task.done) return false;
  if (doneFilter.value === "done" && !task.done) return false;
  if (categoryFilter.value !== "all" && task.category !== categoryFilter.value) {
    return false;
  }
  return true;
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
    if (task.done) item.classList.add("done");

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = task.done;
    checkbox.addEventListener("change", () => toggleDone(task));

    const label = document.createElement("span");
    label.textContent = formatTask(task);

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "מחק";
    deleteButton.addEventListener("click", () => deleteTask(task));

    item.append(checkbox, label, deleteButton);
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

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const title = titleInput.value.trim();
  if (title === "") {
    statusText.textContent = "צריך לכתוב כותרת למשימה";
    return;
  }

  const newTask = {
    title: title,
    due_date: dateInput.value || null,
    category: categorySelect.value,
  };

  const response = await fetch("/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(newTask),
  });

  if (!response.ok) {
    statusText.textContent = "לא הצלחתי להוסיף את המשימה";
    return;
  }

  form.reset();
  loadTasks();
});

aiForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const text = aiInput.value.trim();
  if (text === "") {
    statusText.textContent = "צריך לכתוב משפט";
    return;
  }

  aiButton.disabled = true;
  statusText.textContent = "חושב...";

  try {
    const response = await fetch("/tasks/from-text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text }),
    });

    if (!response.ok) {
      statusText.textContent = "לא הצלחתי להוסיף את המשימה";
      return;
    }

    aiForm.reset();
    await loadTasks();
  } catch {
    statusText.textContent = "אין חיבור לשרת";
  } finally {
    aiButton.disabled = false;
  }
});

loadTasks();