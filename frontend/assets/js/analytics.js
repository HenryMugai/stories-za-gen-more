let sessionToken = localStorage.getItem("sessionToken");

/* ================= INIT SESSION ================= */
export async function initSession() {
    if (sessionToken) return sessionToken;

    const res = await fetch("/api/start-session", {
        method: "POST"
    });

    const data = await res.json();
    sessionToken = data.session_token;

    localStorage.setItem("sessionToken", sessionToken);

    return sessionToken;
}

/* ================= CORE TRACK ================= */
async function sendEvent(event_type, event_data = {}) {
    if (!sessionToken) return;

    try {
        await fetch("/api/track", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session_token: sessionToken,
                event_type,
                page: window.location.pathname,
                event_data
            })
        });
    } catch (err) {
        console.warn("Tracking failed", err);
    }
}

/* ================= TRACKERS ================= */

export async function trackPageView() {
    await initSession();
    sendEvent("page_view");
}

export function trackCTA(action) {
    sendEvent("cta_click", { action });
}

export function trackSource() {
    const urlParams = new URLSearchParams(window.location.search);
    const source = urlParams.get("source") || "direct";

    sendEvent("source_detected", { source });
}

export function trackScroll() {
    let tracked = false;

    window.addEventListener("scroll", () => {
        if (!tracked && window.scrollY > 100) {
            tracked = true;
            sendEvent("scroll_depth", { depth: "100px" });
        }
    });
}

/* 🔥 MISSING FUNCTIONS (CRITICAL FIX) */

export function trackStep(step) {
    sendEvent("step_view", { step });
}

export function trackEvent(type, data = {}) {
    sendEvent(type, data);
}