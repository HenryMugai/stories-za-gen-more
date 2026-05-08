const sessionToken = localStorage.getItem("sessionToken");

let story = "";
let name = "";
let image = null;

const DEFAULT_BG = "/assets/images/landing.jpeg";

/* ================= LOAD ================= */
async function loadData() {

    const localData = JSON.parse(localStorage.getItem("kibaoData"));
    const localImage = localStorage.getItem("kibaoImage");

    /* LOCAL FIRST */
    if (localData) {
        story = localData.story || "";
        name = localData.name || "";
        image = localImage;

        render();
    }

    /* DB FALLBACK */
    if (sessionToken) {
        try {
            const res = await fetch(`/api/result/${sessionToken}`);
            const data = await res.json();

            if (data && data.story_text) {
                story = data.story_text;
                name = data.display_name;
                image = data.file_path;

                render(true);
            }
        } catch (e) {
            console.warn("DB fetch failed");
        }
    }

    trackEvent("result_view");
}

loadData();

/* ================= RENDER ================= */
function render(fromDB = false) {

    console.log("RENDER DATA:", { story, name, image });

    const imgEl = document.getElementById("finalImage");

    if (!image) {
        imgEl.src = DEFAULT_BG;
        return;
    }

    if (fromDB) {
        imgEl.src = `/uploads/photos/${image.split('/').pop()}`;
    } else {
        imgEl.src = image;
    }
}

/* ================= TRACK ================= */
function trackEvent(type) {
    if (!sessionToken) return;

    fetch("/api/track", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            session_token: sessionToken,
            event_type: type,
            page: "/result",
            event_data: {}
        })
    }).catch(() => {});
}

/* ================= DOWNLOAD ================= */
async function downloadPoster() {

    const canvas = await html2canvas(document.getElementById("poster"));

    const link = document.createElement("a");
    link.download = "kibao-story.png";
    link.href = canvas.toDataURL();
    link.click();

    trackEvent("card_downloaded");
}

/* ================= SHARE ================= */
async function sharePoster() {

    const canvas = await html2canvas(document.getElementById("poster"), {
        scale: 2
    });

    canvas.toBlob(async (blob) => {

        const file = new File([blob], "kibao-story.png", {
            type: "image/png"
        });

        if (navigator.canShare && navigator.canShare({ files: [file] })) {

            await navigator.share({
                files: [file],
                title: "My Kibao Story 🔥",
                text: "Check out my Kibao moment 🍸"
            });

        } else {
            const link = document.createElement("a");
            link.href = canvas.toDataURL();
            link.download = "kibao-story.png";
            link.click();
        }

        trackEvent("card_shared");
    });
}

/* ================= RESTART ================= */
function restart() {
    localStorage.clear();
    window.location.href = "/";
}