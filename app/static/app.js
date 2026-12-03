const taskList = document.getElementById("task-list");
const statusText = document.getElementById("status");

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

loadTasks();