"use strict";

document.addEventListener("DOMContentLoaded", () => {
    setupHeaderScrollState();
    setupDesktopDropdowns();
    setupWorldLinkMobileNavigation();
    setupWhatsAppWidget();
    setupBackToTop();
    setupWorldLinkFooter();
});


/* =========================================================
   HEADER SCROLL STATE
   ========================================================= */

function setupHeaderScrollState() {
    const header = document.getElementById(
        "site-header"
    );

    if (!header) {
        return;
    }

    let ticking = false;

    function updateHeader() {
        header.classList.toggle(
            "is-scrolled",
            window.scrollY > 8
        );

        ticking = false;
    }

    function requestUpdate() {
        if (ticking) {
            return;
        }

        ticking = true;

        window.requestAnimationFrame(
            updateHeader
        );
    }

    window.addEventListener(
        "scroll",
        requestUpdate,
        {
            passive: true,
        }
    );

    updateHeader();
}


/* =========================================================
   DESKTOP NAVIGATION DROPDOWNS
   One owner only: click + hover + keyboard.
   ========================================================= */

function setupDesktopDropdowns() {
    const dropdowns = Array.from(
        document.querySelectorAll(
            "[data-dropdown]"
        )
    );

    const overlay = document.getElementById(
        "site-nav-overlay"
    );

    if (!dropdowns.length) {
        return;
    }

    const desktopQuery =
        window.matchMedia(
            "(min-width: 961px)"
        );

    const hideTimers = new WeakMap();
    const closeTimers = new WeakMap();

    let activeDropdown = null;


    function clearTimer(
        timerMap,
        dropdown
    ) {
        const timer =
            timerMap.get(dropdown);

        if (!timer) {
            return;
        }

        window.clearTimeout(timer);
        timerMap.delete(dropdown);
    }


    function updateBodyState() {
        const hasOpenDropdown =
            dropdowns.some((dropdown) =>
                dropdown.classList.contains(
                    "is-open"
                )
            );

        document.body.classList.toggle(
            "has-navigation-dropdown",
            hasOpenDropdown
        );

        if (overlay) {
            overlay.setAttribute(
                "aria-hidden",
                hasOpenDropdown
                    ? "false"
                    : "true"
            );

            overlay.tabIndex =
                hasOpenDropdown
                    ? 0
                    : -1;
        }
    }


    function finishHide(
        dropdown,
        panel
    ) {
        if (
            !dropdown.classList.contains(
                "is-open"
            )
        ) {
            panel.hidden = true;
        }

        hideTimers.delete(dropdown);
    }


    function closeDropdown(
        dropdown,
        {
            immediate = false,
        } = {}
    ) {
        const trigger =
            dropdown.querySelector(
                "[data-dropdown-trigger]"
            );

        const panel =
            dropdown.querySelector(
                "[data-dropdown-panel]"
            );

        clearTimer(
            closeTimers,
            dropdown
        );

        clearTimer(
            hideTimers,
            dropdown
        );

        dropdown.classList.remove(
            "is-open"
        );

        trigger?.setAttribute(
            "aria-expanded",
            "false"
        );

        if (activeDropdown === dropdown) {
            activeDropdown = null;
        }

        updateBodyState();

        if (!panel) {
            return;
        }

        if (immediate) {
            panel.hidden = true;
            return;
        }

        const timer =
            window.setTimeout(
                () => {
                    finishHide(
                        dropdown,
                        panel
                    );
                },
                210
            );

        hideTimers.set(
            dropdown,
            timer
        );
    }


    function closeAllDropdowns({
        immediate = false,
    } = {}) {
        dropdowns.forEach((dropdown) => {
            closeDropdown(
                dropdown,
                {
                    immediate,
                }
            );
        });
    }


    function openDropdown(dropdown) {
        if (!desktopQuery.matches) {
            return;
        }

        const trigger =
            dropdown.querySelector(
                "[data-dropdown-trigger]"
            );

        const panel =
            dropdown.querySelector(
                "[data-dropdown-panel]"
            );

        if (!trigger || !panel) {
            return;
        }

        if (
            activeDropdown &&
            activeDropdown !== dropdown
        ) {
            closeDropdown(
                activeDropdown,
                {
                    immediate: true,
                }
            );
        }

        clearTimer(
            closeTimers,
            dropdown
        );

        clearTimer(
            hideTimers,
            dropdown
        );

        panel.hidden = false;

        window.requestAnimationFrame(() => {
            dropdown.classList.add(
                "is-open"
            );

            trigger.setAttribute(
                "aria-expanded",
                "true"
            );

            activeDropdown = dropdown;
            updateBodyState();
        });
    }


    function scheduleClose(dropdown) {
        clearTimer(
            closeTimers,
            dropdown
        );

        const timer =
            window.setTimeout(
                () => {
                    closeDropdown(
                        dropdown
                    );
                },
                170
            );

        closeTimers.set(
            dropdown,
            timer
        );
    }


    dropdowns.forEach((dropdown) => {
        const trigger =
            dropdown.querySelector(
                "[data-dropdown-trigger]"
            );

        const panel =
            dropdown.querySelector(
                "[data-dropdown-panel]"
            );

        if (!trigger || !panel) {
            return;
        }


        trigger.addEventListener(
            "click",
            (event) => {
                event.preventDefault();
                event.stopPropagation();

                const isOpen =
                    dropdown.classList.contains(
                        "is-open"
                    );

                if (isOpen) {
                    closeDropdown(dropdown);
                } else {
                    openDropdown(dropdown);
                }
            }
        );


        dropdown.addEventListener(
            "pointerenter",
            () => {
                if (
                    desktopQuery.matches &&
                    window.matchMedia(
                        "(hover: hover)"
                    ).matches
                ) {
                    openDropdown(dropdown);
                }
            }
        );


        dropdown.addEventListener(
            "pointerleave",
            () => {
                if (desktopQuery.matches) {
                    scheduleClose(dropdown);
                }
            }
        );


        dropdown.addEventListener(
            "focusin",
            () => {
                openDropdown(dropdown);
            }
        );


        dropdown.addEventListener(
            "focusout",
            (event) => {
                if (
                    !dropdown.contains(
                        event.relatedTarget
                    )
                ) {
                    scheduleClose(dropdown);
                }
            }
        );


        panel.addEventListener(
            "click",
            (event) => {
                event.stopPropagation();

                if (
                    event.target.closest("a")
                ) {
                    closeDropdown(
                        dropdown,
                        {
                            immediate: true,
                        }
                    );
                }
            }
        );
    });


    overlay?.addEventListener(
        "click",
        () => {
            closeAllDropdowns();
        }
    );


    document.addEventListener(
        "click",
        (event) => {
            if (
                !event.target.closest(
                    "[data-dropdown]"
                )
            ) {
                closeAllDropdowns();
            }
        }
    );


    document.addEventListener(
        "keydown",
        (event) => {
            if (event.key !== "Escape") {
                return;
            }

            const trigger =
                activeDropdown?.querySelector(
                    "[data-dropdown-trigger]"
                );

            closeAllDropdowns();

            trigger?.focus();
        }
    );


    desktopQuery.addEventListener(
        "change",
        () => {
            closeAllDropdowns({
                immediate: true,
            });
        }
    );
}


/* =========================================================
   WORLDLINK MOBILE NAVIGATION
   ========================================================= */

function setupWorldLinkMobileNavigation() {
    const button = document.getElementById(
        "wl-mobile-menu-button"
    );

    const navigation = document.getElementById(
        "wl-mobile-navigation"
    );

    const overlay = document.getElementById(
        "wl-mobile-navigation-overlay"
    );

    if (
        !button ||
        !navigation ||
        !overlay
    ) {
        return;
    }

    const detailsElements = Array.from(
        navigation.querySelectorAll("details")
    );

    let closeTimer = null;


    function isOpen() {
        return navigation.classList.contains(
            "is-visible"
        );
    }


    function clearCloseTimer() {
        if (!closeTimer) {
            return;
        }

        window.clearTimeout(closeTimer);
        closeTimer = null;
    }


    function openNavigation() {
        clearCloseTimer();

        navigation.hidden = false;
        overlay.hidden = false;

        navigation.setAttribute(
            "aria-hidden",
            "false"
        );

        overlay.setAttribute(
            "aria-hidden",
            "false"
        );

        button.setAttribute(
            "aria-expanded",
            "true"
        );

        button.setAttribute(
            "aria-label",
            "Close navigation"
        );

        button.classList.add(
            "is-open"
        );

        document.body.classList.add(
            "navigation-locked"
        );

        window.requestAnimationFrame(() => {
            navigation.classList.add(
                "is-visible"
            );

            overlay.classList.add(
                "is-visible"
            );
        });
    }


    function closeNavigation({
        immediate = false,
        returnFocus = false,
    } = {}) {
        clearCloseTimer();

        navigation.classList.remove(
            "is-visible"
        );

        overlay.classList.remove(
            "is-visible"
        );

        navigation.setAttribute(
            "aria-hidden",
            "true"
        );

        overlay.setAttribute(
            "aria-hidden",
            "true"
        );

        button.setAttribute(
            "aria-expanded",
            "false"
        );

        button.setAttribute(
            "aria-label",
            "Open navigation"
        );

        button.classList.remove(
            "is-open"
        );

        document.body.classList.remove(
            "navigation-locked"
        );


        const finishClosing = () => {
            navigation.hidden = true;
            overlay.hidden = true;

            detailsElements.forEach(
                (detailsElement) => {
                    detailsElement.open = false;
                }
            );

            if (returnFocus) {
                button.focus();
            }
        };


        if (immediate) {
            finishClosing();
            return;
        }


        closeTimer =
            window.setTimeout(
                finishClosing,
                260
            );
    }


    button.addEventListener(
        "click",
        (event) => {
            event.preventDefault();
            event.stopPropagation();

            if (isOpen()) {
                closeNavigation();
            } else {
                openNavigation();
            }
        }
    );


    overlay.addEventListener(
        "click",
        () => {
            closeNavigation({
                returnFocus: true,
            });
        }
    );


    navigation.addEventListener(
        "click",
        (event) => {
            const link =
                event.target.closest("a");

            if (link) {
                closeNavigation({
                    immediate: true,
                });
            }
        }
    );


    detailsElements.forEach(
        (detailsElement) => {
            detailsElement.addEventListener(
                "toggle",
                () => {
                    if (
                        !detailsElement.open
                    ) {
                        return;
                    }

                    detailsElements.forEach(
                        (otherDetailsElement) => {
                            if (
                                otherDetailsElement !==
                                detailsElement
                            ) {
                                otherDetailsElement.open = false;
                            }
                        }
                    );
                }
            );
        }
    );


    document.addEventListener(
        "keydown",
        (event) => {
            if (
                event.key === "Escape" &&
                isOpen()
            ) {
                closeNavigation({
                    returnFocus: true,
                });
            }
        }
    );


    window.addEventListener(
        "resize",
        () => {
            if (
                window.innerWidth > 960 &&
                isOpen()
            ) {
                closeNavigation({
                    immediate: true,
                });
            }
        },
        {
            passive: true,
        }
    );
}


/* =========================================================
   WHATSAPP CHAT
   Animated open/close, realistic quick actions.
   ========================================================= */

function setupWhatsAppWidget() {
    const widget = document.getElementById(
        "whatsapp-widget"
    );

    const toggle = document.getElementById(
        "whatsapp-toggle"
    );

    const panel = document.getElementById(
        "whatsapp-panel"
    );

    const closeButton = document.getElementById(
        "whatsapp-close"
    );

    const form = document.getElementById(
        "whatsapp-form"
    );

    const messageField = document.getElementById(
        "whatsapp-message"
    );

    const quickActions = Array.from(
        document.querySelectorAll(
            "[data-whatsapp-template]"
        )
    );

    if (
        !widget ||
        !toggle ||
        !panel ||
        !closeButton ||
        !form ||
        !messageField
    ) {
        return;
    }

    let hideTimer = null;


    function normalizeWhatsAppPhone(
        rawPhone
    ) {
        let phone =
            String(rawPhone || "")
                .replace(/\D/g, "");

        if (
            phone.startsWith("0") &&
            phone.length >= 10
        ) {
            phone =
                `255${phone.slice(1)}`;
        }

        return phone;
    }


    const phone =
        normalizeWhatsAppPhone(
            widget.dataset.phone
        );


    function clearHideTimer() {
        if (!hideTimer) {
            return;
        }

        window.clearTimeout(hideTimer);
        hideTimer = null;
    }


    function openPanel() {
        clearHideTimer();

        panel.hidden = false;

        panel.setAttribute(
            "aria-hidden",
            "false"
        );

        toggle.setAttribute(
            "aria-expanded",
            "true"
        );

        toggle.classList.add(
            "is-open"
        );

        document.body.classList.add(
            "whatsapp-is-open"
        );

        window.requestAnimationFrame(() => {
            panel.classList.add(
                "is-visible"
            );
        });

        window.setTimeout(() => {
            messageField.focus({
                preventScroll: true,
            });
        }, 230);
    }


    function closePanel({
        returnFocus = false,
        immediate = false,
    } = {}) {
        clearHideTimer();

        panel.classList.remove(
            "is-visible"
        );

        panel.setAttribute(
            "aria-hidden",
            "true"
        );

        toggle.setAttribute(
            "aria-expanded",
            "false"
        );

        toggle.classList.remove(
            "is-open"
        );

        document.body.classList.remove(
            "whatsapp-is-open"
        );


        const finish = () => {
            panel.hidden = true;

            if (returnFocus) {
                toggle.focus();
            }
        };


        if (immediate) {
            finish();
            return;
        }


        hideTimer =
            window.setTimeout(
                finish,
                230
            );
    }


    toggle.addEventListener(
        "click",
        (event) => {
            event.stopPropagation();

            if (panel.hidden) {
                openPanel();
            } else {
                closePanel();
            }
        }
    );


    closeButton.addEventListener(
        "click",
        () => {
            closePanel({
                returnFocus: true,
            });
        }
    );


    quickActions.forEach(
        (button) => {
            button.addEventListener(
                "click",
                () => {
                    messageField.value =
                        button.dataset
                            .whatsappTemplate ||
                        "";

                    messageField.focus();
                }
            );
        }
    );


    panel.addEventListener(
        "click",
        (event) => {
            event.stopPropagation();
        }
    );


    form.addEventListener(
        "submit",
        (event) => {
            event.preventDefault();

            const message =
                messageField.value.trim();

            if (!message) {
                messageField.focus();
                return;
            }

            if (!phone) {
                window.alert(
                    "The WhatsApp number has not been configured."
                );

                return;
            }

            const whatsappUrl =
                `https://wa.me/${phone}` +
                `?text=${encodeURIComponent(message)}`;

            const whatsappWindow =
                window.open(
                    whatsappUrl,
                    "_blank",
                    "noopener,noreferrer"
                );

            if (whatsappWindow) {
                whatsappWindow.opener = null;
            }
        }
    );


    document.addEventListener(
        "click",
        (event) => {
            if (
                !panel.hidden &&
                !event.target.closest(
                    ".whatsapp-widget"
                )
            ) {
                closePanel();
            }
        }
    );


    document.addEventListener(
        "keydown",
        (event) => {
            if (
                event.key === "Escape" &&
                !panel.hidden
            ) {
                closePanel({
                    returnFocus: true,
                });
            }
        }
    );
}


/* =========================================================
   BACK TO TOP + SCROLL PROGRESS RING
   ========================================================= */

function setupBackToTop() {
    const button = document.getElementById(
        "back-to-top"
    );

    const progressCircle =
        button?.querySelector(
            "[data-scroll-progress]"
        );

    if (!button) {
        return;
    }

    let ticking = false;


    function updateProgress() {
        const documentElement =
            document.documentElement;

        const maxScroll =
            Math.max(
                0,
                documentElement.scrollHeight -
                window.innerHeight
            );

        const progress =
            maxScroll > 0
                ? Math.min(
                    100,
                    Math.max(
                        0,
                        (
                            window.scrollY /
                            maxScroll
                        ) * 100
                    )
                )
                : 0;

        if (progressCircle) {
            progressCircle.style.strokeDashoffset =
                String(
                    100 - progress
                );
        }

        button.classList.toggle(
            "is-visible",
            window.scrollY > 480
        );

        ticking = false;
    }


    function requestProgressUpdate() {
        if (ticking) {
            return;
        }

        ticking = true;

        window.requestAnimationFrame(
            updateProgress
        );
    }


    window.addEventListener(
        "scroll",
        requestProgressUpdate,
        {
            passive: true,
        }
    );


    window.addEventListener(
        "resize",
        requestProgressUpdate,
        {
            passive: true,
        }
    );


    button.addEventListener(
        "click",
        () => {
            const prefersReducedMotion =
                window.matchMedia(
                    "(prefers-reduced-motion: reduce)"
                ).matches;

            window.scrollTo({
                top: 0,
                behavior:
                    prefersReducedMotion
                        ? "auto"
                        : "smooth",
            });
        }
    );


    updateProgress();
}


/* =========================================================
   WORLDLINK FOOTER
   Connected network + lightweight reveal animation.
   ========================================================= */

function setupWorldLinkFooter() {
    const footer = document.querySelector(
        "[data-worldlink-footer]"
    );

    if (!footer) {
        return;
    }

    const prefersReducedMotion =
        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        );


    /* -----------------------------------------------------
       Footer content reveals
       ----------------------------------------------------- */

    const revealSelectors = [
        ".footer-intro__content",
        ".footer-intro__actions",
        ".footer-brand",
        ".footer-column",
        ".footer-bottom",
    ];

    const revealItems = [];

    revealSelectors.forEach((selector) => {
        footer
            .querySelectorAll(selector)
            .forEach((item, index) => {
                item.classList.add("footer-reveal");

                item.style.setProperty(
                    "--footer-reveal-delay",
                    `${Math.min(index, 4) * 55}ms`
                );

                revealItems.push(item);
            });
    });


    if (
        prefersReducedMotion.matches ||
        !("IntersectionObserver" in window)
    ) {
        revealItems.forEach((item) => {
            item.classList.add("is-visible");
        });
    } else {
        const revealObserver =
            new IntersectionObserver(
                (entries, observer) => {
                    entries.forEach((entry) => {
                        if (!entry.isIntersecting) {
                            return;
                        }

                        entry.target.classList.add(
                            "is-visible"
                        );

                        observer.unobserve(
                            entry.target
                        );
                    });
                },
                {
                    threshold: 0.08,
                    rootMargin: "0px 0px -7% 0px",
                }
            );

        revealItems.forEach((item) => {
            revealObserver.observe(item);
        });
    }


    /* -----------------------------------------------------
       Connected network canvas
       ----------------------------------------------------- */

    const canvas = footer.querySelector(
        "[data-footer-network]"
    );

    if (!canvas) {
        return;
    }

    const context = canvas.getContext(
        "2d",
        {
            alpha: true,
        }
    );

    if (!context) {
        return;
    }

    let width = 0;
    let height = 0;
    let points = [];
    let animationFrame = 0;
    let lastFrame = 0;
    let footerVisible = false;
    let pageVisible = !document.hidden;
    let resizeTimer = 0;

    const frameInterval = 1000 / 30;


    function getPointCount() {
        if (window.innerWidth <= 560) {
            return 15;
        }

        if (window.innerWidth <= 900) {
            return 22;
        }

        return 31;
    }


    function buildPoints() {
        const startX =
            window.innerWidth <= 820
                ? 0.18
                : 0.42;

        const usableWidth =
            0.97 - startX;

        points = Array.from(
            {
                length: getPointCount(),
            },
            (_, index) => ({
                x:
                    width *
                    (
                        startX +
                        Math.random() *
                            usableWidth
                    ),

                y:
                    height *
                    (
                        0.04 +
                        Math.random() * 0.92
                    ),

                vx:
                    (
                        Math.random() - 0.5
                    ) * 0.09,

                vy:
                    (
                        Math.random() - 0.5
                    ) * 0.09,

                radius:
                    index % 8 === 0
                        ? 3.7
                        : index % 3 === 0
                            ? 2.4
                            : 1.7,

                blue:
                    index % 5 === 0,

                green:
                    index % 13 === 0,
            })
        );
    }


    function resizeCanvas() {
        const rect =
            footer.getBoundingClientRect();

        const ratio = Math.min(
            window.devicePixelRatio || 1,
            1.5
        );

        width = Math.max(
            1,
            Math.round(rect.width)
        );

        height = Math.max(
            1,
            Math.round(footer.scrollHeight)
        );

        canvas.width =
            Math.round(width * ratio);

        canvas.height =
            Math.round(height * ratio);

        canvas.style.width =
            `${width}px`;

        canvas.style.height =
            `${height}px`;

        context.setTransform(
            ratio,
            0,
            0,
            ratio,
            0,
            0
        );

        buildPoints();
        drawNetwork();
    }


    function drawNetwork() {
        context.clearRect(
            0,
            0,
            width,
            height
        );

        const maxDistance =
            window.innerWidth <= 820
                ? 145
                : 185;

        const maxDistanceSquared =
            maxDistance * maxDistance;


        for (
            let firstIndex = 0;
            firstIndex < points.length;
            firstIndex += 1
        ) {
            const first =
                points[firstIndex];

            for (
                let secondIndex =
                    firstIndex + 1;
                secondIndex < points.length;
                secondIndex += 1
            ) {
                const second =
                    points[secondIndex];

                const dx =
                    first.x -
                    second.x;

                const dy =
                    first.y -
                    second.y;

                const distanceSquared =
                    dx * dx +
                    dy * dy;

                if (
                    distanceSquared >
                    maxDistanceSquared
                ) {
                    continue;
                }

                const distance =
                    Math.sqrt(
                        distanceSquared
                    );

                const alpha =
                    0.11 *
                    (
                        1 -
                        distance /
                            maxDistance
                    );

                context.beginPath();

                context.moveTo(
                    first.x,
                    first.y
                );

                context.lineTo(
                    second.x,
                    second.y
                );

                context.lineWidth = 1;

                context.strokeStyle =
                    `rgba(92, 191, 232, ${alpha})`;

                context.stroke();
            }
        }


        points.forEach((point) => {
            context.beginPath();

            context.arc(
                point.x,
                point.y,
                point.radius,
                0,
                Math.PI * 2
            );

            if (point.green) {
                context.fillStyle =
                    "rgba(64, 180, 119, 0.46)";
            } else if (point.blue) {
                context.fillStyle =
                    "rgba(80, 177, 226, 0.58)";
            } else {
                context.fillStyle =
                    "rgba(179, 218, 235, 0.27)";
            }

            context.fill();
        });
    }


    function updatePoints() {
        const minX =
            window.innerWidth <= 820
                ? width * 0.14
                : width * 0.4;

        const maxX =
            width - 8;

        const minY = 8;
        const maxY =
            height - 8;


        points.forEach((point) => {
            point.x += point.vx;
            point.y += point.vy;

            if (
                point.x < minX ||
                point.x > maxX
            ) {
                point.vx *= -1;
            }

            if (
                point.y < minY ||
                point.y > maxY
            ) {
                point.vy *= -1;
            }

            point.x = Math.max(
                minX,
                Math.min(
                    maxX,
                    point.x
                )
            );

            point.y = Math.max(
                minY,
                Math.min(
                    maxY,
                    point.y
                )
            );
        });
    }


    function animate(timestamp) {
        animationFrame = 0;

        if (
            prefersReducedMotion.matches ||
            !footerVisible ||
            !pageVisible
        ) {
            return;
        }

        if (
            timestamp - lastFrame >=
            frameInterval
        ) {
            lastFrame = timestamp;

            updatePoints();
            drawNetwork();
        }

        animationFrame =
            window.requestAnimationFrame(
                animate
            );
    }


    function startAnimation() {
        if (
            animationFrame ||
            prefersReducedMotion.matches ||
            !footerVisible ||
            !pageVisible
        ) {
            return;
        }

        animationFrame =
            window.requestAnimationFrame(
                animate
            );
    }


    function stopAnimation() {
        if (!animationFrame) {
            return;
        }

        window.cancelAnimationFrame(
            animationFrame
        );

        animationFrame = 0;
    }


    if ("IntersectionObserver" in window) {
        const footerObserver =
            new IntersectionObserver(
                (entries) => {
                    footerVisible =
                        Boolean(
                            entries[0]
                                ?.isIntersecting
                        );

                    if (footerVisible) {
                        startAnimation();
                    } else {
                        stopAnimation();
                    }
                },
                {
                    threshold: 0.02,
                }
            );

        footerObserver.observe(footer);
    } else {
        footerVisible = true;
    }


    document.addEventListener(
        "visibilitychange",
        () => {
            pageVisible =
                !document.hidden;

            if (pageVisible) {
                startAnimation();
            } else {
                stopAnimation();
            }
        }
    );


    window.addEventListener(
        "resize",
        () => {
            window.clearTimeout(
                resizeTimer
            );

            resizeTimer =
                window.setTimeout(
                    () => {
                        resizeCanvas();
                        startAnimation();
                    },
                    140
                );
        },
        {
            passive: true,
        }
    );


    resizeCanvas();

    if (prefersReducedMotion.matches) {
        drawNetwork();
    } else {
        startAnimation();
    }
}

