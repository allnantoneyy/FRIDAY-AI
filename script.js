// FRIDAY AI - Voice Assistant

const voiceButton = document.querySelector(".voice-button");

const assistantArea = document.querySelector(".assistant-area");

// Create voice feedback area
const feedback = document.createElement("div");
feedback.style.marginTop = "25px";
feedback.style.color = "#c4b5fd";
feedback.style.fontSize = "13px";
feedback.style.lineHeight = "1.8";
assistantArea.appendChild(feedback);

// Browser speech recognition
const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {

    const recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    // Select a female voice if available
  function getFemaleVoice() {
    return speechSynthesis.getVoices()
        .find(voice => voice.name === "Samantha");
}

 function speak(text) {
    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    const fridayVoice = window.speechSynthesis
        .getVoices()
        .find(voice => voice.name === "Samantha");

    if (fridayVoice) {
        speech.voice = fridayVoice;
        speech.lang = fridayVoice.lang;
    }

    speech.rate = 0.92;
    speech.pitch = 1.0;
    speech.volume = 1.0;

    window.speechSynthesis.speak(speech);
}
    function showAvailableVoices() {
    const voices = window.speechSynthesis.getVoices();

    voices.forEach((voice, index) => {
        console.log(index, voice.name, voice.lang);
    });
}

window.speechSynthesis.onvoiceschanged = showAvailableVoices;
showAvailableVoices();

    // Start listening
    voiceButton.addEventListener("click", () => {

        feedback.textContent = "FRIDAY is listening... 🎧";
        voiceButton.innerHTML = "Listening...";

        try {
            recognition.start();
        } catch (error) {
            feedback.textContent = "Please wait and try again.";
        }

    });

    // When speech is recognized
recognition.onresult = (event) => {

    const userText = event.results[0][0].transcript;

    feedback.textContent = "You: " + userText;
    feedback.textContent += "\nFRIDAY is thinking...";

    askFriday(userText).then((reply) => {

        feedback.textContent += "\nFRIDAY: " + reply;

        speak(reply);

    });

};

    // Listening stopped
    recognition.onend = () => {
        voiceButton.innerHTML = "🎙 Start a conversation";
    };

    // Error handling
    recognition.onerror = (event) => {

        voiceButton.innerHTML = "🎙 Start a conversation";

        if (event.error === "not-allowed") {
            feedback.textContent =
                "Microphone permission denied. Please allow microphone access.";
        } else {
            feedback.textContent =
                "Voice error: " + event.error + ". Please try again.";
        }

    };

} else {

    feedback.textContent =
        "Speech recognition is not supported in this browser. Try Google Chrome.";

}
async function askFriday(message) {
    saveSearchHistory(message);

if (
    searchHistoryDashboard &&
    searchHistoryDashboard.style.display !== "none"
) {
    loadSearchHistory();
}
    try {
        const response = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
           body: JSON.stringify({
    message: message,
    session_id: "alan-friday-session"
})
        });

        const data = await response.json();

        console.log("FRIDAY:", data.reply);

        return data.reply;

    } catch (error) {
        console.error("FRIDAY connection error:", error);
        return "Sorry, I cannot connect to my server.";
    }
}
// FRIDAY TEXT CHAT

const chatInput = document.getElementById("chatInput");
const sendButton = document.getElementById("sendButton");
const chatMessages = document.getElementById("chatMessages");
// FORMAT FRIDAY SEARCH RESULTS
function renderFridayMessage(container, text) {
    container.innerHTML = "";
    container.style.whiteSpace = "pre-wrap";
    container.style.lineHeight = "1.8";

    const urlPattern = /(https?:\/\/[^\s]+)/g;
    const parts = text.split(urlPattern);

    parts.forEach(part => {
        if (/^https?:\/\//.test(part)) {
            const link = document.createElement("a");
            link.href = part;
            link.textContent = "Open website ↗";
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.style.color = "#a78bfa";
            link.style.textDecoration = "underline";

            container.appendChild(link);
        } else {
            container.appendChild(document.createTextNode(part));
        }
    });
}

async function sendChatMessage() {

    const message = chatInput.value.trim();

    if (!message) return;

    // Show user message
    const userBubble = document.createElement("div");
    userBubble.className = "chat-message user-message";
    userBubble.textContent = message;

    chatMessages.appendChild(userBubble);

    chatInput.value = "";

    // Show thinking message
    const thinkingBubble = document.createElement("div");
    thinkingBubble.className = "chat-message friday-message";
    thinkingBubble.textContent = "FRIDAY is thinking...";
    chatMessages.appendChild(thinkingBubble);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Get AI reply
    const reply = await askFriday(message);
    console.log("FRIDAY REPLY:", reply);

    renderFridayMessage(thinkingBubble, reply);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Send button
sendButton.addEventListener("click", sendChatMessage);

// Enter key
chatInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendChatMessage();
    }
});
// FRIDAY MEMORY DASHBOARD

const memoryMenu = document.getElementById("memoryMenu");
const memoryDashboard = document.getElementById("memoryDashboard");
const memoryList = document.getElementById("memoryList");
const memoryCount = document.getElementById("memoryCount");
const refreshMemory = document.getElementById("refreshMemory");

async function loadMemories() {
    memoryList.textContent = "Loading memories...";

    try {
        const response = await fetch("http://127.0.0.1:8000/memory");

        if (!response.ok) {
            throw new Error("Could not load memories");
        }

        const data = await response.json();
        const memories = data.memories || [];

        memoryCount.textContent = memories.length;
        memoryList.innerHTML = "";

        if (memories.length === 0) {
            memoryList.textContent = "No memories saved yet.";
            return;
        }

        memories.forEach(memory => {
            const card = document.createElement("div");
            card.className = "memory-card";

            const heading = document.createElement("h3");
            heading.textContent = memory.key.replaceAll("_", " ");

            const value = document.createElement("p");
            value.textContent = memory.value;

            card.appendChild(heading);
card.appendChild(value);
// EDIT MEMORY BUTTON
const editButton = document.createElement("button");
editButton.textContent = "✏️ Edit";
editButton.className = "edit-memory-btn";

editButton.addEventListener("click", async () => {
    const newValue = prompt("Enter the updated memory:", memory.value);

    if (newValue === null || !newValue.trim()) return;

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/memory/${encodeURIComponent(memory.key)}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    key: memory.key,
                    value: newValue.trim()
                })
            }
        );

        if (!response.ok) throw new Error("Update failed");

        await loadMemories();
    } catch (error) {
        alert("Unable to update memory.");
        console.error(error);
    }
});

card.appendChild(editButton);

const deleteButton = document.createElement("button");
deleteButton.textContent = "🗑 Delete";
deleteButton.className = "delete-memory-btn";

deleteButton.addEventListener("click", async () => {
    if (!confirm("Are you sure you want to delete this memory?")) return;

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/memory/${encodeURIComponent(memory.key)}`,
            { method: "DELETE" }
        );

        if (!response.ok) throw new Error("Delete failed");

        await loadMemories();
    } catch (error) {
        alert("Unable to delete memory.");
        console.error(error);
    }
});

card.appendChild(deleteButton);
memoryList.appendChild(card);
        });

    } catch (error) {
        memoryList.textContent = "Unable to load memories. Check whether FRIDAY server is running.";
        console.error(error);
    }
}

if (memoryMenu) {
    memoryMenu.addEventListener("click", () => {
        hideAllDashboards();

        memoryDashboard.style.display = "block";
        loadMemories();

        memoryMenu.classList.add("active");
    });
}
// DASHBOARD NAVIGATION

const dashboardMenu = document.getElementById("dashboardMenu");

if (dashboardMenu) {
    dashboardMenu.addEventListener("click", () => {

        memoryDashboard.style.display = "none";

        document.querySelectorAll(
            ".main-content > .welcome, .main-content > .assistant-area, .main-content > .chat-section, .main-content > .quick-actions"
        ).forEach(section => {
            section.style.display = "";
        });

    });
}
// ADD MEMORY FORM
const addMemory = document.getElementById("addMemory");
const addMemoryForm = document.getElementById("addMemoryForm");
const cancelMemory = document.getElementById("cancelMemory");

addMemory.addEventListener("click", () => {
    addMemoryForm.style.display = "block";
});

cancelMemory.addEventListener("click", () => {
    addMemoryForm.style.display = "none";
});
// SAVE NEW MEMORY
const saveMemoryButton = document.getElementById("saveMemory");

saveMemoryButton.addEventListener("click", async () => {
    const key = document.getElementById("newMemoryKey").value.trim();
    const value = document.getElementById("newMemoryValue").value.trim();

    if (!key || !value) {
        alert("Please enter both memory title and value.");
        return;
    }

    try {
        const response = await fetch("http://127.0.0.1:8000/memory", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ key: key, value: value })
        });

        if (!response.ok) {
            throw new Error("Memory could not be saved");
        }

        alert("Memory saved successfully!");

        document.getElementById("newMemoryKey").value = "";
        document.getElementById("newMemoryValue").value = "";
        addMemoryForm.style.display = "none";

        loadMemories();

    } catch (error) {
        alert("Unable to save memory. Check FRIDAY server.");
        console.error(error);
    }
});
// CONVERSATIONS NAVIGATION

const conversationsMenu = document.getElementById("conversationsMenu");

if (conversationsMenu) {
    conversationsMenu.addEventListener("click", () => {
        showMainDashboard();
    });
}
// FRIDAY REMINDER NOTIFICATIONS

const notifiedReminders = new Set();

async function checkFridayNotifications() {
    try {
        const response = await fetch(
            "http://127.0.0.1:8000/reminders/due?session_id=alan-friday-session"
        );

        if (!response.ok) return;

        const data = await response.json();
        const reminders = data.due_reminders || [];

        reminders.forEach(reminder => {
            if (!notifiedReminders.has(reminder.id)) {

                notifiedReminders.add(reminder.id);

                alert(
                    "🔔 FRIDAY REMINDER\n\n" +
                    reminder.reminder_text
                );
            }
        });

    } catch (error) {
        console.log("FRIDAY reminder check:", error);
    }
}

// Check every 15 seconds
setInterval(checkFridayNotifications, 15000);

// Check immediately when website opens
checkFridayNotifications();

// ===== FRIDAY DAILY PLANNER REMINDERS =====

const addReminderButton = document.getElementById("addReminderButton");
const reminderText = document.getElementById("reminderText");
const reminderTime = document.getElementById("reminderTime");
const reminderList = document.getElementById("reminderList");
const reminderCount = document.getElementById("reminderCount");

function formatReminderDate(dateString) {
    const date = new Date(dateString);

    return date.toLocaleString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: true
    });
}

async function loadPlannerReminders() {
    try {
        const response = await fetch(
            "http://127.0.0.1:8000/reminders?session_id=alan-friday-session"
        );

        if (!response.ok) throw new Error("Could not load reminders");

        const data = await response.json();
        const reminders = data.reminders || [];

        reminderCount.textContent = reminders.length;

        if (reminders.length === 0) {
            reminderList.innerHTML = "<p>No reminders yet.</p>";
            return;
        }

        reminderList.innerHTML = reminders.map(reminder => `
            <div class="planner-reminder-card">
                <div>
                    <h4>${reminder.reminder_text}</h4>
                    <p>${formatReminderDate(reminder.remind_at)}</p>
                </div>
                <button onclick="deletePlannerReminder(${reminder.id})">
                    Delete
                </button>
            </div>
        `).join("");

    } catch (error) {
        console.error("Planner error:", error);
        reminderList.innerHTML = "<p>Unable to load reminders.</p>";
    }
}

if (addReminderButton) {
    addReminderButton.addEventListener("click", async () => {
        const text = reminderText.value.trim();
        const time = reminderTime.value;

        if (!text || !time) {
            alert("Please enter reminder and date/time.");
            return;
        }

        const selectedTime = new Date(time);

        if (selectedTime <= new Date()) {
            alert("Please select a future date and time.");
            return;
        }

        try {
            const response = await fetch("http://127.0.0.1:8000/reminders", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    session_id: "alan-friday-session",
                    reminder_text: text,
                    remind_at: time
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Reminder save failed");
            }

            alert("Reminder saved successfully!");
            reminderText.value = "";
            reminderTime.value = "";

            loadPlannerReminders();

        } catch (error) {
            console.error("Save reminder error:", error);
            alert("Unable to save reminder. Check backend.");
        }
    });
}

async function deletePlannerReminder(id) {
    try {
        const response = await fetch(
            `http://127.0.0.1:8000/reminders/${id}?session_id=alan-friday-session`,
            { method: "DELETE" }
        );

        if (!response.ok) throw new Error("Delete failed");

        loadPlannerReminders();

    } catch (error) {
        alert("Unable to delete reminder.");
        console.error(error);
    }
}
    // FRIDAY TASK MANAGEMENT

const taskTitle = document.getElementById("taskTitle");
const addTaskButton = document.getElementById("addTaskButton");
const taskList = document.getElementById("taskList");

async function loadTasks() {
    try {
        const response = await fetch(
            "http://127.0.0.1:8000/tasks?session_id=alan-friday-session"
        );

        const data = await response.json();
        const tasks = data.tasks || [];

        if (tasks.length === 0) {
            taskList.innerHTML = "<p>No tasks yet.</p>";
            return;
        }

        taskList.innerHTML = tasks.map(task => `
            <div class="planner-reminder-card">
                <div>
                    <h4>${task.task_title}</h4>
                    <p>${task.status}</p>
                </div>

                ${task.status === "pending" ? `
                    <button onclick="completePlannerTask(${task.id})">
                        Complete
                    </button>
                ` : ""}

                <button onclick="deletePlannerTask(${task.id})">
                    Delete
                </button>
            </div>
        `).join("");

    } catch (error) {
        console.error("Task loading error:", error);
        taskList.innerHTML = "<p>Unable to load tasks.</p>";
    }
}

if (addTaskButton) {
    addTaskButton.addEventListener("click", async () => {
        const title = taskTitle.value.trim();

        if (!title) {
            alert("Please enter a task.");
            return;
        }

        const response = await fetch("http://127.0.0.1:8000/tasks", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session_id: "alan-friday-session",
                task_title: title
            })
        });

        if (!response.ok) {
            alert("Unable to add task.");
            return;
        }

        taskTitle.value = "";
        alert("Task added successfully!");
        loadTasks();
    });
}

async function completePlannerTask(id) {
    const response = await fetch(
        `http://127.0.0.1:8000/tasks/${id}/complete?session_id=alan-friday-session`,
        { method: "PUT" }
    );

    if (response.ok) loadTasks();
    else alert("Unable to complete task.");
}

async function deletePlannerTask(id) {
    const response = await fetch(
        `http://127.0.0.1:8000/tasks/${id}?session_id=alan-friday-session`,
        { method: "DELETE" }
    );

    if (response.ok) loadTasks();
    else alert("Unable to delete task.");
}

loadTasks();


// ===== FRIDAY NAVIGATION =====

const remindersMenu = document.getElementById("remindersMenu");
const remindersDashboard = document.getElementById("remindersDashboard");
const pinnedTasksMenu = document.getElementById("pinnedTasksMenu");
const pinnedTasksDashboard = document.getElementById("pinnedTasksDashboard");
const studyPlannerMenu = document.getElementById("studyPlannerMenu");
const studyPlannerDashboard = document.getElementById("studyPlannerDashboard");
const searchHistoryMenu = document.getElementById("searchHistoryMenu");
const searchHistoryDashboard = document.getElementById("searchHistoryDashboard");
const latestNewsMenu = document.getElementById("latestNewsMenu");
const latestNewsDashboard = document.getElementById("latestNewsDashboard");
const projectsDashboard = document.getElementById("projectsDashboard");
// Projects Form Elements
const projectForm = document.getElementById("projectForm");
const addProjectBtn = document.getElementById("addProjectBtn");
const cancelProjectBtn = document.getElementById("cancelProjectBtn");
const projectName = document.getElementById("projectName");
const projectDescription = document.getElementById("projectDescription");
const projectDeadline = document.getElementById("projectDeadline");
const saveProjectBtn = document.getElementById("saveProjectBtn");
const projectsGrid = document.getElementById("projectsGrid");


function hideAllDashboards() {
    memoryDashboard.style.display = "none";
    remindersDashboard.style.display = "none";
    pinnedTasksDashboard.style.display = "none";
    addMemoryForm.style.display = "none";
    studyPlannerDashboard.style.display = "none";
    searchHistoryDashboard.style.display = "none";
    latestNewsDashboard.style.display = "none";
    projectsDashboard.style.display = "none";
    

    document.querySelectorAll(
        ".main-content > .welcome, .main-content > .dashboard-grid, .main-content > .quick-actions"
    ).forEach(section => {
        section.style.display = "none";
    });

    document.querySelectorAll(".menu-item").forEach(item => {
        item.classList.remove("active");
    });
}

function showMainDashboard() {
    hideAllDashboards();

    document.querySelectorAll(
        ".main-content > .welcome, .main-content > .dashboard-grid, .main-content > .quick-actions"
    ).forEach(section => {
        section.style.display = "";
    });

    conversationsMenu.classList.add("active");
}
// LATEST NEWS NAVIGATION
if (latestNewsMenu) {
    latestNewsMenu.addEventListener("click", () => {
        hideAllDashboards();

        latestNewsDashboard.style.display = "block";
        loadLatestNews("general");
        latestNewsMenu.classList.add("active");
        latestNewsMenu.classList.add("active");
    });
}
// SEARCH HISTORY NAVIGATION
if (searchHistoryMenu) {
    searchHistoryMenu.addEventListener("click", () => {
        hideAllDashboards();
        searchHistoryDashboard.style.display = "block";
        loadSearchHistory();
        searchHistoryMenu.classList.add("active");
    });
}
// ===== FRIDAY SEARCH HISTORY =====

const searchHistoryList = document.getElementById("searchHistoryList");
const searchHistoryCount = document.getElementById("searchHistoryCount");
const clearSearchHistoryButton = document.getElementById("clearSearchHistory");

function getSearchHistory() {
    return JSON.parse(
        localStorage.getItem("fridaySearchHistory") || "[]"
    );
}

function saveSearchHistory(query) {
    if (!query || !query.trim()) return;

    const history = getSearchHistory();

    history.unshift({
        query: query.trim(),
        timestamp: new Date().toISOString()
    });

    const uniqueHistory = history.filter((item, index, array) =>
        array.findIndex(
            entry => entry.query.toLowerCase() === item.query.toLowerCase()
        ) === index
    ).slice(0, 50);

    localStorage.setItem(
        "fridaySearchHistory",
        JSON.stringify(uniqueHistory)
    );
}

function loadSearchHistory() {
    const history = getSearchHistory();

    searchHistoryCount.textContent = history.length;
    searchHistoryList.innerHTML = "";

    if (history.length === 0) {
        searchHistoryList.innerHTML = "<p>No recent searches yet.</p>";
        return;
    }

    history.forEach(item => {
        const card = document.createElement("div");
        card.className = "planner-reminder-card";

        const title = document.createElement("h4");
        title.textContent = item.query;

        const time = document.createElement("p");
        time.textContent = new Date(item.timestamp).toLocaleString("en-IN");

        card.appendChild(title);
        card.appendChild(time);

        searchHistoryList.appendChild(card);
    });
}

if (clearSearchHistoryButton) {
    clearSearchHistoryButton.addEventListener("click", () => {
        if (!confirm("Clear all search history?")) return;

        localStorage.removeItem("fridaySearchHistory");
        loadSearchHistory();
    });
}

// REMINDERS NAVIGATION
if (remindersMenu) {
    remindersMenu.addEventListener("click", () => {
        hideAllDashboards();

        remindersDashboard.style.display = "block";
        loadPlannerReminders();

        remindersMenu.classList.add("active");
    });
}
// PINNED TASKS NAVIGATION
if (pinnedTasksMenu) {
    pinnedTasksMenu.addEventListener("click", () => {
        hideAllDashboards();

        pinnedTasksDashboard.style.display = "block";
        loadTasks();

        pinnedTasksMenu.classList.add("active");
    });
}
    // STUDY PLANNER NAVIGATION

if (studyPlannerMenu) {
    studyPlannerMenu.addEventListener("click", () => {

        hideAllDashboards();

        studyPlannerDashboard.style.display = "block";

        studyPlannerMenu.classList.add("active");

    });
}
// LOAD SUBJECTS
const addSubjectButton = document.getElementById("addSubjectButton");
const subjectNameInput = document.getElementById("subjectName");
const subjectList = document.getElementById("subjectList");
const totalSubjects = document.getElementById("totalSubjects");

async function loadSubjects() {

    try {

        const response = await fetch("http://127.0.0.1:8000/subjects");

        const data = await response.json();
        const marksSubject = document.getElementById("marksSubject");
const materialSubject = document.getElementById("materialSubject");

marksSubject.innerHTML = '<option value="">Select Subject</option>';
materialSubject.innerHTML = '<option value="">Select Subject</option>';

data.subjects.forEach(subject => {
    const marksOption = document.createElement("option");
    marksOption.value = subject.id;
    marksOption.textContent = subject.subject_name;
    marksSubject.appendChild(marksOption);

    const materialOption = document.createElement("option");
    materialOption.value = subject.id;
    materialOption.textContent = subject.subject_name;
    materialSubject.appendChild(materialOption);
});

totalSubjects.textContent = data.subjects.length;


        subjectList.innerHTML = "";

        if (data.subjects.length === 0) {
            subjectList.innerHTML = "<p>No subjects added yet.</p>";
            return;
        }

        
data.subjects.forEach(subject => {

    const subjectCard = document.createElement("div");
    subjectCard.className = "future-stat-card";

    const title = document.createElement("h3");
    title.textContent = subject.subject_name;

    const editButton = document.createElement("button");
    editButton.textContent = "Edit";

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete";

    editButton.addEventListener("click", async () => {

        const newName = prompt(
            "Enter new subject name:",
            subject.subject_name
        );

        if (!newName || !newName.trim()) return;

        const response = await fetch(
            `http://127.0.0.1:8000/subjects/${subject.id}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    subject_name: newName.trim(),
                    subject_code: subject.subject_code || "",
                    semester: subject.semester || ""
                })
            }
        );

        if (response.ok) {
            await loadSubjects();
        } else {
            alert("Unable to update subject.");
        }
    });

    deleteButton.addEventListener("click", async () => {

        if (!confirm("Delete this subject?")) return;

        const response = await fetch(
            `http://127.0.0.1:8000/subjects/${subject.id}`,
            { method: "DELETE" }
        );

        if (response.ok) {
            await loadSubjects();
        } else {
            alert("Unable to delete subject.");
        }
    });

    subjectCard.appendChild(title);
    subjectCard.appendChild(editButton);
    subjectCard.appendChild(deleteButton);

    subjectList.appendChild(subjectCard);

});


    } catch (error) {
        console.error("Unable to load subjects:", error);
    }
}

addSubjectButton.addEventListener("click", async () => {

    const subjectName = subjectNameInput.value.trim();

    if (!subjectName) {
        alert("Please enter a subject name.");
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:8000/subjects", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                subject_name: subjectName
            })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Unable to add subject.");
            return;
        }

        subjectNameInput.value = "";

        await loadSubjects();

    } catch (error) {
        console.error("Subject error:", error);
        alert("Cannot connect to FRIDAY backend.");
    }

});

loadSubjects();


// STUDY PLANNER - ADD MARKS

const addMarksButton = document.getElementById("addMarksButton");

async function loadMarks() {

    try {

        const response = await fetch("http://127.0.0.1:8000/marks");
        const data = await response.json();
        
        const marksList = document.getElementById("marksList");

        document.getElementById("totalMarks").textContent =
            data.marks.length;

        marksList.innerHTML = "";

        if (data.marks.length === 0) {
            marksList.innerHTML = "<p>No marks recorded yet.</p>";
            return;
        }

        data.marks.forEach(mark => {

            const card = document.createElement("div");
            card.className = "future-stat-card";

            const title = document.createElement("h3");
            title.textContent = mark.subject_name;

            const exam = document.createElement("p");
            exam.textContent = mark.exam_name;

            const score = document.createElement("p");
            score.textContent =
                `${mark.obtained_marks} / ${mark.total_marks}`;

            const percentage = document.createElement("h2");
            percentage.textContent = `${mark.percentage}%`;

            card.appendChild(title);
            card.appendChild(exam);
            card.appendChild(score);
            card.appendChild(percentage);

            marksList.appendChild(card);

        });

    } catch (error) {
        console.error("Unable to load marks:", error);
    }
}
    
addMarksButton.addEventListener("click", async () => {

    const subjectId = document.getElementById("marksSubject").value;
    const examName = document.getElementById("examName").value.trim();
    const obtained = Number(document.getElementById("obtainedMarks").value);
    const total = Number(document.getElementById("totalMarksInput").value);

    if (!subjectId || !examName ||
        document.getElementById("obtainedMarks").value === "" ||
        document.getElementById("totalMarksInput").value === "") {
        alert("Please fill all marks details.");
        return;
    }

    if (total <= 0 || obtained < 0 || obtained > total) {
        alert("Please enter valid marks.");
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:8000/marks", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                subject_id: Number(subjectId),
                exam_name: examName,
                obtained_marks: obtained,
                total_marks: total
            })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Unable to save marks.");
            return;
        }

        document.getElementById("examName").value = "";
        document.getElementById("obtainedMarks").value = "";
        document.getElementById("totalMarksInput").value = "";

        await loadMarks();

        alert("Marks saved successfully!");

    } catch (error) {
        console.error("Marks error:", error);
        alert("Cannot connect to FRIDAY backend.");
    }

});

loadMarks();
// STUDY MATERIALS - UPLOAD FILE

const uploadMaterialButton =
    document.getElementById("uploadMaterialButton");
    console.log("Upload button:", uploadMaterialButton);

uploadMaterialButton.addEventListener("click", async (event) => {

    event.preventDefault();
    event.stopPropagation();

    const subjectId =
        document.getElementById("materialSubject").value;

    const fileInput =
        document.getElementById("materialFile");

    const file = fileInput.files[0];

    if (!subjectId || !file) {
        alert("Please select a subject and a file.");
        return;
    }

    const formData = new FormData();

    formData.append("subject_id", subjectId);
    formData.append("file", file);

    try {

        const response = await fetch(
            "http://127.0.0.1:8000/study-materials/upload",
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Upload failed.");
            return;
        }

        alert("Study material uploaded successfully!");

        fileInput.value = "";

        await loadMaterials();
      

    } catch (error) {

        console.error("Material upload error:", error);
        alert("Cannot connect to FRIDAY backend.");

    }

});
// STUDY MATERIALS - LOAD AND DISPLAY

async function loadMaterials() {

    try {

        const response = await fetch(
            "http://127.0.0.1:8000/study-materials"
        );

        const data = await response.json();

        const materialsList =
            document.getElementById("materialsList");

        materialsList.innerHTML = "";

        if (data.materials.length === 0) {
            materialsList.innerHTML =
                "<p>No study materials uploaded yet.</p>";
            return;
        }

        data.materials.forEach(material => {

            const card = document.createElement("div");
            card.className = "future-stat-card";

            const title = document.createElement("h3");
            title.textContent = material.original_filename;

            const subject = document.createElement("p");
            subject.textContent = material.subject_name;

            const downloadButton = document.createElement("button");
            downloadButton.textContent = "Open / Download";

            downloadButton.addEventListener("click", () => {

                window.open(
                    `http://127.0.0.1:8000/study-materials/${material.id}/download`,
                    "_blank"
                );

            });

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", async () => {

                if (!confirm("Delete this study material?")) return;

                const deleteResponse = await fetch(
                    `http://127.0.0.1:8000/study-materials/${material.id}`,
                    { method: "DELETE" }
                );

                if (deleteResponse.ok) {
                    await loadMaterials();
                } else {
                    alert("Unable to delete material.");
                }

            });

            card.appendChild(title);
            card.appendChild(subject);
            card.appendChild(downloadButton);
            card.appendChild(deleteButton);

            materialsList.appendChild(card);

        });

    } catch (error) {

        console.error("Unable to load materials:", error);

    }

}

loadMaterials();

// ===== FRIDAY LATEST NEWS =====

const latestNewsList = document.getElementById("latestNewsList");
const refreshNewsButton = document.getElementById("refreshNewsButton");
const newsCategoryButtons = document.querySelectorAll(".news-category");

// Load news from FRIDAY backend
async function loadLatestNews(category = "general") {

    if (!latestNewsList) return;

    latestNewsList.innerHTML = "<p>Loading latest news...</p>";

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/news?category=${encodeURIComponent(category)}`
        );

        if (!response.ok) {
            throw new Error("Unable to fetch news");
        }

        const data = await response.json();

        latestNewsList.innerHTML = "";

        if (!data.articles || data.articles.length === 0) {
            latestNewsList.innerHTML = "<p>No news available.</p>";
            return;
        }

        data.articles.forEach(article => {

            const card = document.createElement("div");
            card.className = "news-card";

            const heading = document.createElement("h3");
            heading.textContent = article.title || "Untitled News";

            const description = document.createElement("p");
            description.textContent =
                article.description || "No description available.";

            const source = document.createElement("span");
            source.textContent =
                article.source?.name || "Unknown Source";

            const link = document.createElement("a");
            link.textContent = "READ FULL ARTICLE ↗";
            link.href = article.url || "#";
            link.target = "_blank";
            link.rel = "noopener noreferrer";

            card.appendChild(heading);
            card.appendChild(description);
            card.appendChild(source);
            card.appendChild(link);

            if (article.image) {
                const image = document.createElement("img");
                image.src = article.image;
                image.alt = "News image";
                image.loading = "lazy";
                card.prepend(image);
            }

            latestNewsList.appendChild(card);
        });

    } catch (error) {
        latestNewsList.innerHTML =
            "<p>Unable to load news. Please try again.</p>";

        console.error("FRIDAY News Error:", error);
    }
}

// Category selection
newsCategoryButtons.forEach(button => {

    button.addEventListener("click", () => {

        newsCategoryButtons.forEach(btn =>
            btn.classList.remove("active")
        );

        button.classList.add("active");

        loadLatestNews(button.dataset.category);
    });
});

// Refresh news
if (refreshNewsButton) {
    refreshNewsButton.addEventListener("click", () => {

        const activeButton =
            document.querySelector(".news-category.active");

        const category = activeButton
            ? activeButton.dataset.category
            : "general";

        loadLatestNews(category);
    });
}


// ===== FRIDAY QUICK ACTIONS =====

const codeAction = document.getElementById("codeAction");
const studyAction = document.getElementById("studyAction");
const reminderAction = document.getElementById("reminderAction");
const careerAction = document.getElementById("careerAction");
const projectsMenu = document.getElementById("projectsMenu");

// Code Assistant
if (codeAction) {
    codeAction.addEventListener("click", () => {
        chatInput.value = "Act as my personal coding assistant. Help me write, understand and debug code step by step.";
        sendChatMessage();
    });
}

// Study Assistant
if (studyAction) {
    studyAction.addEventListener("click", () => {
        showMainDashboard();

        chatInput.value = "Act as my personal study assistant. Help me understand topics step by step, prepare clear notes, explain difficult concepts, create exam questions and help me study effectively.";

        sendChatMessage();
    });
}

// Reminders Dashboard
if (reminderAction) {
    reminderAction.addEventListener("click", () => {
        hideAllDashboards();
        remindersDashboard.style.display = "block";
        remindersMenu.classList.add("active");
    });
}

// Career Guide
if (careerAction) {
    careerAction.addEventListener("click", () => {
        showMainDashboard();

        chatInput.value = "Act as my personal career guide. Help me explore career options, skills, courses, education paths and career planning step by step. Ask about my interests and goals before recommending a path.";

        sendChatMessage();
    });
}
// Projects Dashboard
if (projectsAction) {
    projectsAction.addEventListener("click", () => {
        hideAllDashboards();
        projectsDashboard.style.display = "block";
        loadProjects();
    });
}
// Projects Sidebar Menu
if (projectsMenu) {
    projectsMenu.addEventListener("click", () => {
        hideAllDashboards();
        projectsDashboard.style.display = "block";
        projectsMenu.classList.add("active");
    });
}
// Open New Project Form
if (addProjectBtn) {
    addProjectBtn.addEventListener("click", () => {
        projectForm.style.display = "block";
    });
}

// Close New Project Form
if (cancelProjectBtn) {
    cancelProjectBtn.addEventListener("click", () => {
        projectForm.style.display = "none";
    });
}
// CREATE AND SAVE PROJECT

if (saveProjectBtn) {
    saveProjectBtn.addEventListener("click", async () => {

        const name = projectName.value.trim();
        const description = projectDescription.value.trim();
        const deadline = projectDeadline.value;

        if (!name) {
            alert("Please enter a project name!");
            return;
        }

        try {
            const response = await fetch("http://127.0.0.1:8000/projects", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    project_name: name,
                    project_description: description,
                    deadline: deadline
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Failed to create project");
            }

            alert("Project created successfully! 🎉");

            projectName.value = "";
            projectDescription.value = "";
            projectDeadline.value = "";
            projectForm.style.display = "none";

            loadProjects();

        } catch (error) {
            alert("Error: " + error.message);
        }
    });
}
// LOAD PROJECTS FROM DATABASE

async function loadProjects() {

    try {
        const response = await fetch("http://127.0.0.1:8000/projects");

        const data = await response.json();

        if (!response.ok) {
            throw new Error("Unable to load projects");
        }

        projectsGrid.innerHTML = "";

        const projects = data.projects || [];

        // Update project statistics
        document.getElementById("totalProjects").textContent = projects.length;

        document.getElementById("activeProjects").textContent =
            projects.filter(project => project.status === "active").length;

        document.getElementById("completedProjects").textContent =
            projects.filter(project => project.status === "completed").length;

        if (projects.length === 0) {
            projectsGrid.innerHTML = `
                <div class="projects-empty">
                    <span>📂</span>
                    <h3>No projects yet</h3>
                    <p>Create your first project and start building something amazing.</p>
                </div>
            `;
            return;
        }

        projects.forEach(project => {

            const projectCard = document.createElement("div");
            projectCard.className = "project-stat-card";
            projectCard.innerHTML = `
    <span>📁</span>
    <h3>${project.project_name}</h3>
    <p>${project.project_description || "No description added"}</p>
    <p>Deadline: ${project.deadline || "Not set"}</p>
    <p>Status: ${project.status}</p>

    <button class="delete-project-btn" data-id="${project.id}">
        🗑 Delete Project
    </button>
`;

            

            projectsGrid.appendChild(projectCard);
            projectCard.querySelector(".delete-project-btn").addEventListener("click", async () => {

    const confirmDelete = confirm(
        `Are you sure you want to delete "${project.project_name}"?`
    );

    if (!confirmDelete) return;

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/projects/${project.id}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Delete failed");
        }

        alert("Project deleted successfully! 🗑️");

        loadProjects();

    } catch (error) {
        alert("Error deleting project: " + error.message);
    }

});

        });

    } catch (error) {
        console.error("Project loading error:", error);
    }
}
