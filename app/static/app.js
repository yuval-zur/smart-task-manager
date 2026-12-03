const taskList = document.getElementById("task-list");
const statusText = document.getElementById("status");
const form = document.getElementById("task-form");
const titleInput = document.getElementById("title-input");
const dateInput = document.getElementById("date-input");
const categorySelect = document.getElementById("category-select");
const aiForm = document.getElementById("ai-form");
const aiInput = document.getElementById("ai-input");
const aiButton = document.getElementById("ai-button");

function formatTask(task) {
  const parts = [task.title];
  if (task.due_date) parts.push(task.due_date);
  if (task.due_time) parts.push(task.due_time.slice(0, 5));
  parts.push(task.category);
  return parts.join(" | ");
}

async function loadTasks() {
  statusText.textContent = "טוען...";

  const response = await fetch("/tasks");
  const tasks = await response.json();

  statusText.textContent = tasks.length === 0 ? "אין משימות עדיין" : "";
  taskList.replaceChildren();

  for (const task of tasks) {
    const item = document.createElement("li");
    item.textContent = formatTask(task);
    taskList.appendChild(item);
  }
}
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