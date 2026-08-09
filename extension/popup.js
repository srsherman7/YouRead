/**
 * YouRead Browser Extension - Popup Script
 * Works in both Chrome and Firefox (Manifest V3).
 * Detects YouTube URLs on the active tab and sends them to the YouRead backend.
 */

// Cross-browser compatibility: Firefox uses `browser`, Chrome uses `chrome`
const api = typeof browser !== 'undefined' ? browser : chrome;

const statusEl = document.getElementById('status');
const urlPreviewEl = document.getElementById('url-preview');
const convertBtn = document.getElementById('convert-btn');
const openAppBtn = document.getElementById('open-app-btn');
const serverUrlInput = document.getElementById('server-url');

let currentUrl = '';

// Load saved server URL
api.storage.local.get(['serverUrl']).then((result) => {
    if (result && result.serverUrl) {
        serverUrlInput.value = result.serverUrl;
    }
}).catch(() => {
    // storage not available or first run - use default
});

// Save server URL on change
serverUrlInput.addEventListener('change', () => {
    const url = serverUrlInput.value.trim();
    api.storage.local.set({ serverUrl: url });
});

// Get the active tab URL
api.tabs.query({ active: true, currentWindow: true }).then((tabs) => {
    if (!tabs || tabs.length === 0) {
        setStatus('Could not access the current tab.', 'error');
        return;
    }

    const tab = tabs[0];
    const url = tab.url || '';

    if (isYouTubeVideo(url)) {
        currentUrl = url;
        setStatus('YouTube video detected! Click below to convert.', 'success');
        urlPreviewEl.textContent = url;
        urlPreviewEl.style.display = 'block';
        convertBtn.disabled = false;
    } else {
        setStatus('Navigate to a YouTube video page to convert it to an article.', '');
        convertBtn.disabled = true;
    }
}).catch(() => {
    setStatus('Could not access the current tab.', 'error');
});

// Convert button click handler
convertBtn.addEventListener('click', async () => {
    if (!currentUrl) return;

    const serverBase = serverUrlInput.value.trim().replace(/\/$/, '');
    
    convertBtn.disabled = true;
    convertBtn.innerHTML = '<span class="spinner"></span> Converting...';

    try {
        // Open the article page in a new tab - it will handle the conversion
        const articleUrl = `${serverBase}/article?url=${encodeURIComponent(currentUrl)}`;
        api.tabs.create({ url: articleUrl });

        setStatus('Article opened in a new tab!', 'success');
        convertBtn.innerHTML = 'Done!';

        // Reset after a moment
        setTimeout(() => {
            convertBtn.innerHTML = 'Convert to Article';
            convertBtn.disabled = false;
        }, 2000);

    } catch (err) {
        setStatus(`Error: ${err.message}`, 'error');
        convertBtn.innerHTML = 'Convert to Article';
        convertBtn.disabled = false;
    }
});

// Open app button
openAppBtn.addEventListener('click', () => {
    const serverBase = serverUrlInput.value.trim().replace(/\/$/, '');
    api.tabs.create({ url: serverBase });
});

// Helpers
function isYouTubeVideo(url) {
    const patterns = [
        /youtube\.com\/watch\?/,
        /youtube\.com\/shorts\//,
        /youtu\.be\//,
    ];
    return patterns.some((p) => p.test(url));
}

function setStatus(message, type) {
    statusEl.textContent = message;
    statusEl.className = 'status' + (type ? ' ' + type : '');
}
