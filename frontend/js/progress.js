const API_URL = "https://tokentrail-48fp.onrender.com";
const token = localStorage.getItem("tokentrail_access_token");
const savedList = document.getElementById("saved-list");
const savedTabs = document.querySelectorAll(".saved-tab");
const savedEndpoints = {
    snippets: "/snippets/bookmarks",
    articles: "/articles/bookmarks",
    models: "/explore/bookmarks/models"
};

let activeSavedType = "snippets";
let currentProfile = null;

const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[char]));

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(API_URL + endpoint, {
        ...options,
        headers: { Authorization: `Bearer ${token}`, ...(options.headers || {}) }
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
        const detail = Array.isArray(data.detail)
            ? data.detail.map(item => item.msg).join(", ")
            : data.detail;
        throw new Error(detail || "Something went wrong.");
    }
    return data;
}

function safeExternalUrl(value) {
    try {
        const url = new URL(value);
        return ["https:", "http:"].includes(url.protocol) ? url.href : "";
    } catch {
        return "";
    }
}

function showMetricError(message) {
    ["streak-stat", "snippets-stat", "articles-stat", "active-days-stat", "activity-total"]
        .forEach(id => { document.getElementById(id).textContent = "â€”"; });
    document.getElementById("activity-message").textContent = message;
    document.getElementById("topic-list").innerHTML = `<p class="dashboard-message">${escapeHTML(message)}</p>`;
    document.getElementById("recent-list").innerHTML = `<p class="dashboard-message">${escapeHTML(message)}</p>`;
    document.getElementById("activity-chart").replaceChildren();
}

function renderProgress(data) {
    document.getElementById("streak-stat").textContent = data.streak;
    document.getElementById("snippets-stat").textContent = data.stats.snippets_explored;
    document.getElementById("articles-stat").textContent = data.stats.articles_explored;
    document.getElementById("active-days-stat").textContent = data.stats.active_days;

    const total = data.activity.reduce((sum, item) => sum + item.count, 0);
    document.getElementById("activity-total").textContent = total;
    const peak = Math.max(1, ...data.activity.map(item => item.count));
    document.getElementById("activity-chart").innerHTML = data.activity.map(day => {
        const label = new Date(`${day.date}T00:00:00Z`).toLocaleDateString("en", {
            timeZone: "UTC", weekday: "short"
        }).toUpperCase();
        const height = day.count ? Math.max(5, Math.round(day.count / peak * 100)) : 0;
        return `<div class="activity-day" title="${escapeHTML(day.date)}: ${day.count} opens">
            <div class="activity-bar${day.count ? " active" : " empty"}" style="height:${height}%" aria-hidden="true"></div>
            <span>${label}</span>
        </div>`;
    }).join("");
    document.getElementById("activity-message").textContent = total
        ? "Each bar counts recorded article and snippet opens."
        : "No learning activity recorded in the last seven days.";

    const topics = document.getElementById("topic-list");
    topics.innerHTML = data.topics.length
        ? data.topics.map(topic => `<div class="topic-progress">
            <div class="topic-heading"><span>${escapeHTML(topic.name)}</span>
            <span>${topic.explored_count} explored</span></div>
        </div>`).join("")
        : '<p class="dashboard-message">Topics will appear after you explore articles or snippets.</p>';

    const recent = document.getElementById("recent-list");
    const seenRecent = new Set();
    const recentItems = (data.recently_explored || []).filter(item => {
        const key = `${item.content_type}:${item.content_id}`;
        if (seenRecent.has(key)) return false;
        seenRecent.add(key);
        return true;
    }).slice(0, 10);

    recent.innerHTML = recentItems.length
        ? recentItems.map(item => {
            const external = safeExternalUrl(item.url);
            const localUrl = item.content_type === "snippet" && item.url
                ? item.url : "";
            const href = external || localUrl;
            const timestamp = new Date(item.explored_at).toLocaleString([], {
                dateStyle: "medium", timeStyle: "short"
            });
            const inner = `<span class="recent-symbol" aria-hidden="true">${item.content_type === "article" ? "AR" : "SN"}</span>
                <span class="recent-copy"><span class="recent-title">${escapeHTML(item.title)}</span>
                <span class="recent-category">${escapeHTML(item.category || item.content_type)} Â· ${escapeHTML(timestamp)}</span></span>
                ${href ? '<span class="recent-arrow" aria-hidden="true">â†—</span>' : ""}`;
            return href
                ? `<a class="recent-item" href="${escapeHTML(href)}"${external ? ' target="_blank" rel="noopener noreferrer"' : ""}>${inner}</a>`
                : `<div class="recent-item">${inner}</div>`;
        }).join("")
        : '<p class="dashboard-message">Your explored articles and snippets will appear here.</p>';
}

// Profile
const userName = document.getElementById("user-name");
const userBio = document.getElementById("user-bio");
const userAvatar = document.getElementById("user-avatar");
const profileUsername = document.getElementById("profile-username-label");
const profileEditor = document.getElementById("profile-editor");
const profileForm = document.getElementById("profile-form");
const editProfileButton = document.getElementById("edit-profile-button");
const usernameInput = document.getElementById("profile-username-input");
const displayNameInput = document.getElementById("profile-display-name");
const bioInput = document.getElementById("profile-bio");
const avatarInput = document.getElementById("profile-avatar-url");
const profileFormMessage = document.getElementById("profile-form-message");

function displayAvatar(profile) {
    userAvatar.replaceChildren();
    const avatarUrl = safeExternalUrl(profile.avatar_url?.trim());
    if (avatarUrl) {
        const image = document.createElement("img");
        image.src = avatarUrl;
        image.alt = "Profile avatar";
        image.onerror = () => {
            userAvatar.textContent = (profile.display_name || profile.username || "U").charAt(0).toUpperCase();
        };
        userAvatar.appendChild(image);
    } else {
        userAvatar.textContent = (profile.display_name || profile.username || "U").charAt(0).toUpperCase();
    }
}

function renderProfile(profile) {
    currentProfile = profile;
    userName.textContent = profile.display_name || profile.username || "TokenTrail User";
    userBio.textContent = profile.bio || "No bio added yet.";
    profileUsername.textContent = `@${profile.username}`;
    displayAvatar(profile);
}

async function loadProfile() {
    if (!token) {
        userName.textContent = "Please log in";
        userBio.textContent = "Log in to view your profile.";
        editProfileButton.disabled = true;
        return;
    }
    try {
        let profile;
        try {
            profile = await apiRequest("/profiles/me");
        } catch (error) {
            if (error.message !== "Profile not found") throw error;
            const authUser = await apiRequest("/auth/me");
            const username = authUser.username || authUser.user_metadata?.username;
            if (!username) throw new Error("Could not retrieve your account username.");
            profile = await apiRequest("/profiles/me", {
                method: "POST", headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ username })
            });
        }
        renderProfile(profile);
    } catch (error) {
        userName.textContent = "Unable to load profile";
        userBio.textContent = error.message;
    }
}

editProfileButton.addEventListener("click", () => {
    if (!currentProfile) return;
    usernameInput.value = currentProfile.username || "";
    displayNameInput.value = currentProfile.display_name || "";
    bioInput.value = currentProfile.bio || "";
    avatarInput.value = currentProfile.avatar_url || "";
    profileFormMessage.textContent = "";
    profileEditor.hidden = false;
});

document.getElementById("cancel-profile-button").addEventListener("click", () => {
    profileEditor.hidden = true;
    profileForm.reset();
});

profileForm.addEventListener("submit", async event => {
    event.preventDefault();
    if (!currentProfile) return;
    const button = document.getElementById("save-profile-button");
    button.disabled = true;
    profileFormMessage.textContent = "Saving changes...";
    try {
        const profile = await apiRequest("/profiles/me", {
            method: "PATCH", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                username: usernameInput.value.trim(),
                display_name: displayNameInput.value.trim(),
                bio: bioInput.value.trim(),
                avatar_url: avatarInput.value.trim()
            })
        });
        renderProfile(profile);
        profileEditor.hidden = true;
        profileForm.reset();
    } catch (error) {
        profileFormMessage.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});

// Saved content
async function loadSavedContent(type) {
    activeSavedType = type;
    savedList.innerHTML = '<p class="loading-state">Loading...</p>';
    if (!token) {
        savedList.innerHTML = "<p>Please log in to view saved content.</p>";
        return;
    }
    try {
        const data = await apiRequest(savedEndpoints[type]);
        const items = Array.isArray(data) ? data : data.items || [];
        if (!items.length) {
            savedList.innerHTML = "<p class='loading-state'>Nothing saved here yet.</p>";
            return;
        }
        savedList.innerHTML = items.map(item => `<article class="saved-item"
            data-id="${escapeHTML(item.id)}" data-url="${escapeHTML(item.url || "")}">
            <div><span class="saved-category">${escapeHTML(item.category || item.model_type || type)}</span>
            <h3>${escapeHTML(item.title || item.name)}</h3></div><span aria-hidden="true">â†—</span>
        </article>`).join("");
    } catch (error) {
        savedList.innerHTML = `<p class="loading-state">${escapeHTML(error.message)}</p>`;
    }
}

savedList.addEventListener("click", event => {
    const item = event.target.closest(".saved-item");
    if (!item) return;
    if (activeSavedType === "snippets") {
        window.location.href = `snippets.html?id=${encodeURIComponent(item.dataset.id)}`;
    } else if (activeSavedType === "articles" && safeExternalUrl(item.dataset.url)) {
        window.open(safeExternalUrl(item.dataset.url), "_blank", "noopener,noreferrer");
    }
});

savedTabs.forEach(tab => tab.addEventListener("click", () => {
    savedTabs.forEach(item => item.classList.remove("active"));
    tab.classList.add("active");
    loadSavedContent(tab.dataset.type);
}));

async function loadProgress() {
    if (!token) {
        showMetricError("Log in to see your learning activity.");
        return;
    }
    try {
        renderProgress(await apiRequest("/progress/me"));
    } catch (error) {
        showMetricError(error.message || "Unable to load learning activity.");
    }
}

document.getElementById("current-date").textContent = new Date().toLocaleDateString("en-IN", {
    day: "numeric", month: "long", year: "numeric"
});
loadProfile();
loadSavedContent("snippets");
loadProgress();
