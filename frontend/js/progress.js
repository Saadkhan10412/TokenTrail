const activity = [
    { day: "MON", value: 45 },
    { day: "TUE", value: 75 },
    { day: "WED", value: 35 },
    { day: "THU", value: 90 },
    { day: "FRI", value: 55 },
    { day: "SAT", value: 100 },
    { day: "SUN", value: 65 }
];

const topics = [
    { name: "Machine Learning", progress: 78 },
    { name: "Generative AI", progress: 62 },
    { name: "Deep Learning", progress: 45 },
    { name: "Neural Networks", progress: 35 },
    { name: "Large Language Models", progress: 25 }
];

const recent = [
    { symbol: "RAG", title: "Vectorless RAG explained", category: "RETRIEVAL / RAG" },
    { symbol: "KD", title: "Knowledge distillation", category: "GENERATIVE AI" },
    { symbol: "ATTN", title: "Understanding attention", category: "NEURAL NETWORKS" },
    { symbol: "EMB", title: "How embeddings work", category: "AI ENGINEERING" }
];

const achievements = [
    { mark: "07", name: "On a roll", description: "Seven-day learning streak." },
    { mark: "25", name: "Curious mind", description: "Twenty-five snippets explored." },
    { mark: "05", name: "Knowledge seeker", description: "Five quizzes completed." },
    { mark: "10", name: "Explorer", description: "Ten AI topics discovered." }
];

document.getElementById("current-date").textContent =
    new Date().toLocaleDateString("en-IN", {
        day: "numeric",
        month: "long",
        year: "numeric"
    });

document.getElementById("activity-chart").innerHTML = activity.map(day => `
    <div class="activity-day">
        <div class="activity-bar ${day.value >= 75 ? "active" : ""}"
             style="height:${day.value}%"
             aria-hidden="true"></div>
        <span>${day.day}</span>
    </div>
`).join("");

document.getElementById("topic-list").innerHTML = topics.map(topic => `
    <div class="topic-progress">
        <div class="topic-heading">
            <span>${topic.name}</span>
            <span>${topic.progress}%</span>
        </div>
        <div class="topic-track" aria-hidden="true">
            <div style="width:${topic.progress}%"></div>
        </div>
    </div>
`).join("");

document.getElementById("recent-list").innerHTML = recent.map(item => `
    <a href="snippets.html" class="recent-item">
        <span class="recent-symbol" aria-hidden="true">${item.symbol}</span>
        <span class="recent-copy">
            <span class="recent-title">${item.title}</span>
            <span class="recent-category">${item.category}</span>
        </span>
        <span class="recent-arrow" aria-hidden="true">↗</span>
    </a>
`).join("");

document.getElementById("achievement-grid").innerHTML = achievements.map(item => `
    <article class="achievement">
        <span class="achievement-mark" aria-hidden="true">${item.mark}</span>
        <h3>${item.name}</h3>
        <p>${item.description}</p>
    </article>
`).join("");


const API_URL = "http://127.0.0.1:8000";
const token = localStorage.getItem("tokentrail_access_token");

const savedList = document.getElementById("saved-list");
const savedTabs = document.querySelectorAll(".saved-tab");

const savedEndpoints = {
    snippets: "/snippets/bookmarks",
    articles: "/articles/bookmarks",
    models: "/models/bookmarks"
};

let activeSavedType = "snippets";

async function loadSavedContent(type) {
    activeSavedType = type;
    savedList.innerHTML = '<p class="loading-state">Loading...</p>';

    if (!token) {
        savedList.innerHTML = "<p>Please log in to view saved content.</p>";
        return;
    }

    try {
        const response = await fetch(API_URL + savedEndpoints[type], {
            headers: {
                Authorization: `Bearer ${token}`
            }
        });

        if (!response.ok) {
            throw new Error("Could not load saved content.");
        }

        const data = await response.json();
        const items = Array.isArray(data) ? data : data.items || [];

        if (!items.length) {
            savedList.innerHTML = "<p class='loading-state'>Nothing saved here yet.</p>";
            return;
        }

        savedList.innerHTML = items.map(item => `
        <article class="saved-item" data-snippet-id="${escapeHTML(item.id)}">
            <div>
                <span class="saved-category">${escapeHTML(item.category || item.model_type || type)}</span>
                <h3>${escapeHTML(item.title || item.name)}</h3>
            </div>
            <span>↗</span>
        </article>
    `).join("");

    } catch (error) {
        savedList.innerHTML = `<p class="loading-state">${error.message}</p>`;
    }
}

savedList.addEventListener("click", event => {
    const item = event.target.closest(".saved-item");
    if (!item || activeSavedType !== "snippets") return;

    window.location.href = `snippets.html?id=${encodeURIComponent(item.dataset.snippetId)}`;
});

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

savedTabs.forEach(tab => {
    tab.addEventListener("click", () => {
        savedTabs.forEach(item => item.classList.remove("active"));
        tab.classList.add("active");
        loadSavedContent(tab.dataset.type);
    });
});

loadSavedContent("snippets");
