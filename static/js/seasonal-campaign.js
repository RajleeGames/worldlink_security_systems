(() => {
    "use strict";
    const sections = Array.from(document.querySelectorAll("[data-wl-season-expiry]"));
    const banner = document.querySelector("[data-wl-season-banner]");
    if (banner) {
        const key = "wl-season-dismiss:" + banner.dataset.wlSeasonBanner;
        const close = banner.querySelector("[data-wl-season-dismiss]");
        if (close) {
            try { if (sessionStorage.getItem(key) === "1") banner.hidden = true; } catch (_) {}
            close.hidden = false;
            close.addEventListener("click", () => {
                banner.hidden = true;
                try { sessionStorage.setItem(key, "1"); } catch (_) {}
            });
        }
    }
    function tick() {
        let alive = false;
        for (const section of sections) {
            const end = Date.parse(section.dataset.wlSeasonExpiry);
            if (!Number.isFinite(end)) continue;
            const remaining = Math.ceil((end - Date.now()) / 1000);
            if (remaining <= 0) {
                section.hidden = true;
                if (section.hasAttribute("data-wl-offers-live")) {
                    const fallback = document.querySelector("[data-wl-offers-empty]");
                    if (fallback) fallback.hidden = false;
                }
                continue;
            }
            alive = true;
            const days = Math.floor(remaining / 86400);
            const h = Math.floor(remaining / 3600) % 24;
            const m = Math.floor(remaining / 60) % 60;
            const s = remaining % 60;
            const pad = n => String(n).padStart(2, "0");
            for (const clock of section.querySelectorAll("[data-wl-countdown]")) {
                clock.textContent = (days ? days + "d " : "") + pad(h) + ":" + pad(m) + ":" + pad(s);
                clock.hidden = false;
            }
        }
        return alive;
    }
    if (tick()) {
        const timer = setInterval(() => { if (!tick()) clearInterval(timer); }, 1000);
    }
})();
