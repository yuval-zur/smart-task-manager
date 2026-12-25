const form = document.getElementById("task-form");
const titleInput = document.getElementById("title-input");
const dateInput = document.getElementById("date-input");
const timeInput = document.getElementById("time-input");
const categorySelect = document.getElementById("category-select");

const aiForm = document.getElementById("ai-form");
const aiInput = document.getElementById("ai-input");
const aiButton = document.getElementById("ai-button");

const openCount = document.getElementById("open-count");

function describeTask(task) {
  const parts = [task.title];
  if (task.due_date) parts.push(task.due_date);
  if (task.due_time) parts.push(task.due_time.slice(0, 5));
  parts.push(task.category);
  return parts.join(" | ");
}

async function loadOpenCount() {
  try {
    const response = await apiFetch("/tasks?done=false");
    if (!response.ok) throw new Error("status " + response.status);
    const openTasks = await response.json();
    openCount.textContent = `${openTasks.length} פתוחות`;
  } catch (error) {
    console.error("מונה הפתוחות נכשל:", error);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const title = titleInput.value.trim();
  if (title === "") {
    showStatus("צריך לכתוב כותרת למשימה", true);
    return;
  }

  const newTask = {
    title: title,
    due_date: dateInput.value || null,
    due_time: timeInput.value || null,
    category: categorySelect.value,
  };

  try {
    const response = await apiFetch("/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(newTask),
    });

    if (!response.ok) {
      showStatus(await errorText(response, "לא הצלחתי להוסיף את המשימה"), true);
      return;
    }

    const created = await response.json();
    form.reset();
    showStatus("נוספה: " + describeTask(created));
    loadOpenCount();
  } catch {
    showStatus("אין חיבור לשרת. בדוק שהשרת רץ ונסה שוב.", true);
  }
});

aiForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const text = aiInput.value.trim();
  if (text === "") {
    showStatus("צריך לכתוב משפט", true);
    return;
  }

  aiButton.disabled = true;
  showStatus("חושב...");

  try {
    const response = await apiFetch("/tasks/from-text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text }),
    });

    if (!response.ok) {
      showStatus(await errorText(response, "לא הצלחתי להוסיף את המשימה"), true);
      return;
    }

    const created = await response.json();
    aiForm.reset();
    showStatus("נוספה: " + describeTask(created));
    loadOpenCount();
  } catch {
    showStatus("אין חיבור לשרת. בדוק שהשרת רץ ונסה שוב.", true);
  } finally {
    aiButton.disabled = false;
  }
});

for (const chip of document.querySelectorAll(".example-chip")) {
  chip.addEventListener("click", () => {
    aiInput.value = chip.textContent.trim();
    aiInput.focus();
  });
}

loadOpenCount();