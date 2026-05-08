function sendEvent(type, data = {}) {
    const sessionToken = localStorage.getItem("sessionToken");

    if (!sessionToken) return;

    fetch("/api/track", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            session_token: sessionToken,
            event_type: type,
            page: "/experience",
            event_data: data
        })
    });
}

export function trackStep(step) {
    sendEvent("step_view", { step });
}

export function trackEvent(type, data = {}) {
    sendEvent(type, data);
}