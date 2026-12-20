const API_URL = "https://tokentrail-48fp.onrender.com";
const ACCESS_KEY = "tokentrail_access_token";
const MAX_COMPARE = 3;

const modeButtons = document.querySelectorAll(".mode-button");
const modelGrid = document.getElementById("model-grid");
const modelSearch = document.getElementById("model-search");
const categoryFilter = document.getElementById("category-filter");
const sortModels = document.getElementById("sort-models");
const directory = document.getElementById("directory");
const emptyState = document.getElementById("empty-state");
const comparePanel = document.getElementById("compare-panel");
const compareButton = document.getElementById("compare-button");
const compareCount = document.getElementById("compare-count");
const compareStatus = document.getElementById("compare-status");
const directoryStatus = document.getElementById("directory-status");
const modelCount = document.getElementById("model-count");
const localConfig = document.getElementById("local-config");
const localRam = document.getElementById("local-ram");
const localStorageInput = document.getElementById("local-storage");
const localGpu = document.getElementById("local-gpu");
const localChip = document.getElementById("local-chip");
const localConfigNote = document.getElementById("local-config-note");
const clearLocalConfig = document.getElementById("clear-local-config");

const LOCAL_CONFIG_KEY = "tokentrail_local_hardware";

function setModelCount(count) {
    if (modelCount) {
        modelCount.textContent = count;
    }
}

const modeContent = {
    free: {
        eyebrow: "ZERO-COST ACCESS",
        title: "Free models.",
        description: "Explore models with free or freemium hosting options."
    },
    paid: {
        eyebrow: "PREMIUM ACCESS",
        title: "Paid models.",
        description: "Compare models available through paid hosting options."
    },
    local: {
        eyebrow: "RUN IT YOURSELF",
        title: "Local models.",
        description: "Explore models available for local hosting."
    }
};

let currentMode = "free";
let models = [];
let selectedModels = [];
let requestNumber = 0;

const pad = number => String(number).padStart(2, "0");

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

function formatLabel(value) {
    if (!value) return "Not specified";

    return value
        .split(/[-_\s]+/)
        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
        .join(" ");
}

function getAccessOptions(model) {
    return (model.hosting_options || []).filter(option => option.is_available);
}

function getModeOptions(model) {
    const options = getAccessOptions(model);

    if (currentMode === "free") {
        return options.filter(option =>
            ["free", "freemium"].includes(option.access_type)
        );
    }

    return options.filter(option => option.access_type === currentMode);
}

function getCapabilities(model) {
    return model.capabilities || [];
}

function getLocalHardwareConfig() {
    return {
        ram: Number(localRam.value) || 0,
        storage: Number(localStorageInput.value) || 0,
        gpu: Number(localGpu.value) || 0,
        chip: localChip.value.trim()
    };
}

function saveLocalHardwareConfig() {
    localStorage.setItem(LOCAL_CONFIG_KEY, JSON.stringify(getLocalHardwareConfig()));
}

function loadLocalHardwareConfig() {
    try {
        const config = JSON.parse(localStorage.getItem(LOCAL_CONFIG_KEY) || "{}");
        localRam.value = config.ram || "";
        localStorageInput.value = config.storage || "";
        localGpu.value = config.gpu || "";
        localChip.value = config.chip || "";
    } catch (error) {
        localRam.value = "";
        localStorageInput.value = "";
        localGpu.value = "";
        localChip.value = "";
    }
}

function getModelHardwareEstimate(model) {
    const text = [
        model.description,
        ...getAccessOptions(model).map(option => option.notes)
    ].filter(Boolean).join(" ");

    const rangeMatches = [...text.matchAll(/(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*GB(?:\s*RAM|\s*or\s*VRAM|\s*\/VRAM)?/gi)];
    const singleMatches = [...text.matchAll(/(?:under|roughly|about|approximately)?\s*(\d+(?:\.\d+)?)\s*GB\s*(?:RAM|VRAM)/gi)];
    const values = [];

    rangeMatches.forEach(match => values.push(Number(match[2])));
    singleMatches.forEach(match => values.push(Number(match[1])));

    const ramGb = values.length ? Math.max(...values) : 4;
    const estimatedStorageGb = Math.ceil(ramGb * 1.5);

    return { ramGb, estimatedStorageGb };
}

function updateLocalConfigNote() {
    if (currentMode !== "local") return;

    const config = getLocalHardwareConfig();

    if (!config.ram && !config.storage) {
        localConfigNote.textContent = "Add RAM and storage to filter the local catalogue.";
        return;
    }

    localConfigNote.textContent =
        `Filtering for ${config.ram ? `${config.ram} GB RAM` : "any RAM"}${config.storage ? ` and ${config.storage} GB free storage` : ""}${config.gpu ? ` with ${config.gpu} GB GPU VRAM` : ""}.`;
}

function updateCompare() {
    compareCount.textContent = selectedModels.length;
    compareButton.disabled = selectedModels.length < 2;
}

function setStatus(message) {
    compareStatus.textContent = message;
}

function updateCategories() {
    const previousValue = categoryFilter.value;

    const categories = new Map();

    models.forEach(model => {
        if (model.model_type) {
            const value = `type:${model.model_type}`;

            categories.set(value, {
                label: `Type: ${formatLabel(model.model_type)}`
            });
        }

        getCapabilities(model).forEach(capability => {
            if (capability.slug) {
                const value = `capability:${capability.slug}`;

                categories.set(value, {
                    label: capability.name || formatLabel(capability.slug)
                });
            }
        });
    });

    categoryFilter.innerHTML = '<option value="all">All categories</option>';

    [...categories.entries()]
        .sort((a, b) => a[1].label.localeCompare(b[1].label))
        .forEach(([value, category]) => {
            const option = document.createElement("option");

            option.value = value;
            option.textContent = category.label;

            categoryFilter.appendChild(option);
        });

    if ([...categoryFilter.options].some(option => option.value === previousValue)) {
        categoryFilter.value = previousValue;
    }
}

async function fetchModels(mode, currentRequest) {
    const token = localStorage.getItem(ACCESS_KEY);

    const headers = {};

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(
        `${API_URL}/explore/models?pricing_type=${encodeURIComponent(mode)}`,
        { headers }
    );

    if (!response.ok) {
        let message = "Unable to load models.";

        try {
            const result = await response.json();
            message = result.detail || message;
        } catch (error) {
            // Keep the default error message.
        }

        if (response.status === 401) {
            message = "Your session may have expired. Please sign in again.";
        }

        throw new Error(message);
    }

    const result = await response.json();

    if (!Array.isArray(result)) {
        throw new Error("Unexpected response received from the models API.");
    }

    if (currentRequest !== requestNumber) return;

    models = result;
    updateCategories();
    renderModels();
}

async function setMode(mode) {
    currentMode = mode;
    selectedModels = [];

    updateCompare();
    setStatus("");

    comparePanel.hidden = true;
    modelGrid.innerHTML = "";
    emptyState.hidden = true;

    modeButtons.forEach(button => {
        button.setAttribute(
            "aria-pressed",
            String(button.dataset.mode === mode)
        );
    });

    const content = modeContent[mode];

    document.getElementById("directory-eyebrow").textContent = content.eyebrow;
    document.getElementById("directory-title").textContent = content.title;
    document.getElementById("directory-description").textContent = content.description;

    directory.hidden = false;
    localConfig.hidden = mode !== "local";

    if (mode === "local") {
        loadLocalHardwareConfig();
        updateLocalConfigNote();
    }

    setModelCount("LOADING...");
    directoryStatus.textContent = "Loading models...";

    const currentRequest = ++requestNumber;

    try {
        await fetchModels(mode, currentRequest);

        if (currentRequest !== requestNumber) return;

        directoryStatus.textContent = "";

    } catch (error) {
        if (currentRequest !== requestNumber) return;

        models = [];
        setModelCount("00 MODELS");
        directoryStatus.textContent = error.message;
        modelGrid.innerHTML = "";
        emptyState.hidden = true;
    }
}

function renderModels() {
    const query = modelSearch.value.toLowerCase().trim();
    const category = categoryFilter.value;
    const hardwareConfig = getLocalHardwareConfig();

    const filtered = models.filter(model => {
        const matchesCategory =
            category === "all" ||
            (
                category.startsWith("type:") &&
                model.model_type === category.slice(5)
            ) ||
            (
                category.startsWith("capability:") &&
                getCapabilities(model).some(
                    capability => capability.slug === category.slice(11)
                )
            );

        const options = getModeOptions(model);

        const searchable = [
            model.name,
            model.slug,
            model.provider?.name,
            model.model_type,
            model.description,
            ...getCapabilities(model).map(item => item.name),
            ...options.map(option => option.platform?.name),
            ...options.map(option => option.access_type)
        ].filter(Boolean).join(" ").toLowerCase();

        if (!matchesCategory || !searchable.includes(query)) return false;

        if (currentMode === "local" && (hardwareConfig.ram || hardwareConfig.storage)) {
            const estimate = getModelHardwareEstimate(model);

            if (hardwareConfig.ram && estimate.ramGb > hardwareConfig.ram) return false;
            if (hardwareConfig.storage && estimate.estimatedStorageGb > hardwareConfig.storage) return false;

            if (hardwareConfig.gpu) {
                const text = [
                    model.description,
                    ...getAccessOptions(model).map(option => option.notes)
                ].filter(Boolean).join(" ").toLowerCase();

                if (text.includes("vram")) {
                    if (estimate.ramGb > hardwareConfig.gpu) return false;
                }
            }
        }

        return true;
    });

    if (sortModels.value === "name-asc") {
        filtered.sort((a, b) => a.name.localeCompare(b.name));
    }

    if (sortModels.value === "name-desc") {
        filtered.sort((a, b) => b.name.localeCompare(a.name));
    }

    setModelCount(`${pad(filtered.length)} MODELS`);

    modelGrid.innerHTML = filtered.map(model => {
        const selected = selectedModels.includes(model.slug);
        const capabilities = getCapabilities(model);
        const hardwareEstimate = currentMode === "local"
            ? getModelHardwareEstimate(model)
            : null;

        const capabilityTags = capabilities.map(capability =>
            `<span>${escapeHTML(capability.name || formatLabel(capability.slug))}</span>`
        ).join("");

        return `
            <article class="model-card">
                <div class="model-card-top">
                    <span class="model-provider">
                        ${escapeHTML(model.provider?.name || "Provider not specified")}
                    </span>
                    ${model.model_type ? `
                        <span class="model-category">
                            ${escapeHTML(formatLabel(model.model_type))}
                        </span>
                    ` : ""}
                </div>

                <h3>${escapeHTML(model.name || "Model name not specified")}</h3>

                <p class="model-card-description">
                    ${escapeHTML(model.description || "Description not specified")}
                </p>

                ${capabilityTags ? `
                    <div class="model-tags">
                        ${capabilityTags}
                    </div>
                ` : ""}
                ${hardwareEstimate ? `
                    <div class="model-tags local-hardware-tags">
                        <span>${hardwareEstimate.ramGb} GB RAM est.</span>
                        <span>${hardwareEstimate.estimatedStorageGb} GB storage est.</span>
                    </div>
                ` : ""}

                <div class="model-card-actions">
                    <button
                        type="button"
                        class="compare-toggle"
                        data-model="${escapeHTML(model.slug)}"
                        aria-pressed="${selected}"
                    >
                        ${selected ? "Selected ✓" : "Compare"}
                    </button>
                </div>
            </article>
        `;
    }).join("");

    emptyState.hidden = filtered.length !== 0;
}

function toggleCompare(slug) {
    if (selectedModels.includes(slug)) {
        selectedModels = selectedModels.filter(item => item !== slug);
    } else if (selectedModels.length === MAX_COMPARE) {
        setStatus(`Compare holds up to ${MAX_COMPARE} models. Remove one to add another.`);
        return;
    } else {
        selectedModels.push(slug);
    }

    setStatus("");
    updateCompare();
    renderModels();
}

function renderComparison() {
    if (selectedModels.length < 2) return;

    const selected = models.filter(model =>
        selectedModels.includes(model.slug)
    );

    const rows = [
        {
            label: "Provider",
            value: model => model.provider?.name || "Not specified"
        },
        {
            label: "Model type",
            value: model => formatLabel(model.model_type)
        },
        {
            label: "Description",
            value: model => model.description || "Not specified"
        },
        {
            label: "Capabilities",
            value: model => getCapabilities(model)
                .map(item => item.name)
                .join(", ") || "Not specified"
        }
    ];

    document.getElementById("comparison-content").innerHTML = `
        <table class="comparison-table">
            <caption class="visually-hidden">Comparison of selected models</caption>
            <thead>
                <tr>
                    <th scope="col">Specification</th>
                    ${selected.map(model =>
                        `<th scope="col">${escapeHTML(model.name)}</th>`
                    ).join("")}
                </tr>
            </thead>
            <tbody>
                ${rows.map(row => `
                    <tr>
                        <th scope="row">${escapeHTML(row.label)}</th>
                        ${selected.map(model =>
                            `<td>${escapeHTML(row.value(model))}</td>`
                        ).join("")}
                    </tr>
                `).join("")}
            </tbody>
        </table>
    `;

    comparePanel.hidden = false;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    comparePanel.scrollIntoView({
        behavior: reducedMotion ? "auto" : "smooth",
        block: "start"
    });
}

modeButtons.forEach(button => {
    button.addEventListener("click", () => {
        setMode(button.dataset.mode);
    });
});

modelSearch.addEventListener("input", renderModels);
categoryFilter.addEventListener("change", renderModels);
sortModels.addEventListener("change", renderModels);

modelGrid.addEventListener("click", event => {
    const button = event.target.closest(".compare-toggle");

    if (button) {
        toggleCompare(button.dataset.model);
    }
});

compareButton.addEventListener("click", renderComparison);

[localRam, localStorageInput, localGpu, localChip].forEach(input => {
    input.addEventListener("input", () => {
        saveLocalHardwareConfig();
        updateLocalConfigNote();
        renderModels();
    });
});

clearLocalConfig.addEventListener("click", () => {
    localRam.value = "";
    localStorageInput.value = "";
    localGpu.value = "";
    localChip.value = "";
    saveLocalHardwareConfig();
    updateLocalConfigNote();
    renderModels();
});

document.getElementById("close-compare").addEventListener("click", () => {
    comparePanel.hidden = true;
});

document.addEventListener("keydown", event => {
    if (event.key === "Escape" && !comparePanel.hidden) {
        comparePanel.hidden = true;
    }
});

setMode("free");