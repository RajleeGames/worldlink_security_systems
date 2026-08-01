"use strict";

document.addEventListener("DOMContentLoaded", () => {
    setupDesktopDropdowns();
    setupWorldLinkMobileNavigation();
    setupWhatsAppWidget();
    setupBackToTop();
});


/* =========================================================
   DESKTOP NAVIGATION DROPDOWNS
   ========================================================= */

function setupDesktopDropdowns() {
    const dropdowns = Array.from(
        document.querySelectorAll("[data-dropdown]")
    );

    const overlay = document.getElementById(
        "site-nav-overlay"
    );

    if (!dropdowns.length) {
        return;
    }

    function closeAllDropdowns() {
        dropdowns.forEach((dropdown) => {
            const trigger = dropdown.querySelector(
                "[data-dropdown-trigger]"
            );

            const panel = dropdown.querySelector(
                "[data-dropdown-panel]"
            );

            dropdown.classList.remove("is-open");

            if (trigger) {
                trigger.setAttribute(
                    "aria-expanded",
                    "false"
                );
            }

            if (panel) {
                panel.hidden = true;
            }
        });

        document.body.classList.remove(
            "has-navigation-dropdown"
        );
    }

    function openDropdown(dropdown) {
        const trigger = dropdown.querySelector(
            "[data-dropdown-trigger]"
        );

        const panel = dropdown.querySelector(
            "[data-dropdown-panel]"
        );

        if (!trigger || !panel) {
            return;
        }

        closeAllDropdowns();

        panel.hidden = false;
        dropdown.classList.add("is-open");

        trigger.setAttribute(
            "aria-expanded",
            "true"
        );

        document.body.classList.add(
            "has-navigation-dropdown"
        );
    }

    dropdowns.forEach((dropdown) => {
        const trigger = dropdown.querySelector(
            "[data-dropdown-trigger]"
        );

        const panel = dropdown.querySelector(
            "[data-dropdown-panel]"
        );

        if (!trigger || !panel) {
            return;
        }

        trigger.addEventListener("click", (event) => {
            event.preventDefault();
            event.stopPropagation();

            const isOpen =
                dropdown.classList.contains("is-open");

            if (isOpen) {
                closeAllDropdowns();
            } else {
                openDropdown(dropdown);
            }
        });

        panel.addEventListener("click", (event) => {
            event.stopPropagation();
        });
    });

    if (overlay) {
        overlay.addEventListener(
            "click",
            closeAllDropdowns
        );
    }

    document.addEventListener("click", (event) => {
        if (!event.target.closest("[data-dropdown]")) {
            closeAllDropdowns();
        }
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            closeAllDropdowns();
        }
    });

    window.addEventListener("resize", () => {
        if (window.innerWidth <= 920) {
            closeAllDropdowns();
        }
    });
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

    const navigationContent = navigation?.querySelector(
        ".wl-mobile-navigation__content"
    );

    if (!button || !navigation || !overlay) {
        console.warn(
            "WorldLink mobile navigation elements were not found."
        );

        return;
    }

    let closeTimer = null;

    function isOpen() {
        return (
            button.getAttribute("aria-expanded") ===
            "true"
        );
    }

    function resetNavigationPosition() {
        if (navigationContent) {
            navigationContent.scrollTop = 0;
        }

        navigation
            .querySelectorAll("details")
            .forEach((detailsElement) => {
                detailsElement.open = false;
            });
    }

    function openNavigation() {
        if (closeTimer) {
            window.clearTimeout(closeTimer);
            closeTimer = null;
        }

        resetNavigationPosition();

        navigation.hidden = false;
        overlay.hidden = false;

        overlay.setAttribute(
            "aria-hidden",
            "false"
        );

        /*
         * Force the browser to render the hidden state before
         * applying the opening animation.
         */
        void navigation.offsetWidth;

        navigation.classList.add("is-visible");
        overlay.classList.add("is-visible");
        button.classList.add("is-open");

        button.setAttribute(
            "aria-expanded",
            "true"
        );

        button.setAttribute(
            "aria-label",
            "Close navigation"
        );

        document.body.classList.add(
            "navigation-locked"
        );
    }

    function closeNavigation({
        immediate = false,
        returnFocus = false,
    } = {}) {
        navigation.classList.remove("is-visible");
        overlay.classList.remove("is-visible");
        button.classList.remove("is-open");

        button.setAttribute(
            "aria-expanded",
            "false"
        );

        button.setAttribute(
            "aria-label",
            "Open navigation"
        );

        overlay.setAttribute(
            "aria-hidden",
            "true"
        );

        document.body.classList.remove(
            "navigation-locked"
        );

        if (closeTimer) {
            window.clearTimeout(closeTimer);
            closeTimer = null;
        }

        const finishClosing = () => {
            navigation.hidden = true;
            overlay.hidden = true;

            if (returnFocus) {
                button.focus();
            }
        };

        if (immediate) {
            finishClosing();
            return;
        }

        closeTimer = window.setTimeout(
            finishClosing,
            240
        );
    }

    button.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();

        if (isOpen()) {
            closeNavigation();
        } else {
            openNavigation();
        }
    });

    overlay.addEventListener("click", () => {
        closeNavigation({
            returnFocus: true,
        });
    });

    navigation.addEventListener("click", (event) => {
        const link = event.target.closest("a");

        if (link) {
            closeNavigation({
                immediate: true,
            });
        }
    });

    /*
     * Keep only one mobile dropdown expanded.
     */
    const detailsElements = Array.from(
        navigation.querySelectorAll("details")
    );

    detailsElements.forEach((detailsElement) => {
        detailsElement.addEventListener(
            "toggle",
            () => {
                if (!detailsElement.open) {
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
    });

    document.addEventListener("keydown", (event) => {
        if (
            event.key === "Escape" &&
            isOpen()
        ) {
            closeNavigation({
                returnFocus: true,
            });
        }
    });

    window.addEventListener("resize", () => {
        if (
            window.innerWidth > 920 &&
            isOpen()
        ) {
            closeNavigation({
                immediate: true,
            });
        }
    });
}
/* =========================================================
   WHATSAPP CHAT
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

    function normalizeWhatsAppPhone(rawPhone) {
        let phone = String(rawPhone || "").replace(
            /\D/g,
            ""
        );

        /*
         * Convert a Tanzanian local number such as
         * 0780850748 into 255780850748.
         */
        if (
            phone.startsWith("0") &&
            phone.length >= 10
        ) {
            phone = `255${phone.slice(1)}`;
        }

        return phone;
    }

    const phone = normalizeWhatsAppPhone(
        widget.dataset.phone
    );

    function openPanel() {
        panel.hidden = false;

        toggle.setAttribute(
            "aria-expanded",
            "true"
        );

        document.body.classList.add(
            "whatsapp-is-open"
        );

        window.setTimeout(() => {
            messageField.focus();
        }, 80);
    }

    function closePanel() {
        panel.hidden = true;

        toggle.setAttribute(
            "aria-expanded",
            "false"
        );

        document.body.classList.remove(
            "whatsapp-is-open"
        );
    }

    toggle.addEventListener("click", (event) => {
        event.stopPropagation();

        if (panel.hidden) {
            openPanel();
        } else {
            closePanel();
        }
    });

    closeButton.addEventListener(
        "click",
        closePanel
    );

    panel.addEventListener("click", (event) => {
        event.stopPropagation();
    });

    form.addEventListener("submit", (event) => {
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

        const whatsappWindow = window.open(
            whatsappUrl,
            "_blank"
        );

        if (whatsappWindow) {
            whatsappWindow.opener = null;
        }
    });

    document.addEventListener("click", (event) => {
        if (
            !panel.hidden &&
            !event.target.closest(".whatsapp-widget")
        ) {
            closePanel();
        }
    });

    document.addEventListener("keydown", (event) => {
        if (
            event.key === "Escape" &&
            !panel.hidden
        ) {
            closePanel();
            toggle.focus();
        }
    });
}


/* =========================================================
   BACK TO TOP
   ========================================================= */

function setupBackToTop() {
    const button = document.getElementById(
        "back-to-top"
    );

    if (!button) {
        return;
    }

    function updateBackToTopVisibility() {
        button.classList.toggle(
            "is-visible",
            window.scrollY > 550
        );
    }

    window.addEventListener(
        "scroll",
        updateBackToTopVisibility,
        {
            passive: true,
        }
    );

    button.addEventListener("click", () => {
        const prefersReducedMotion =
            window.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches;

        window.scrollTo({
            top: 0,
            behavior: prefersReducedMotion
                ? "auto"
                : "smooth",
        });
    });

    updateBackToTopVisibility();
}