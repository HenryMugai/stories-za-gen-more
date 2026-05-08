window.addEventListener("load", () => {
    const loader = document.getElementById("loader");

    setTimeout(() => {
        if (loader) loader.classList.add("hide");

        document.body.style.overflow = "auto";
    }, 1000);
});
