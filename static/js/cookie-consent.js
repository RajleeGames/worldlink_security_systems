(function () {
    "use strict";

    const CONSENT_COOKIE = "wl_cookie_consent";
    const VALID_CHOICES = new Set([
        "necessary",
        "analytics"
    ]);

    function getCookie(name) {
        const prefix = name + "=";
        const parts = document.cookie.split(";");

        for (const part of parts) {
            const value = part.trim();

            if (value.startsWith(prefix)) {
                return decodeURIComponent(
                    value.slice(prefix.length)
                );
            }
        }

        return "";
    }

    function setFallbackPreference(choice) {
        const maxAge = 180 * 24 * 60 * 60;
        const secure = (
            window.location.protocol === "https:"
            ? "; Secure"
            : ""
        );

        document.cookie = (
            CONSENT_COOKIE
            + "="
            + encodeURIComponent(choice)
            + "; Path=/; Max-Age="
            + maxAge
            + "; SameSite=Lax"
            + secure
        );
    }

    document.addEventListener(
        "DOMContentLoaded",
        function () {
            const banner = document.getElementById(
                "wl-cookie-consent"
            );

            if (!banner) {
                return;
            }

            const endpoint = banner.dataset.endpoint;
            const acceptButton = document.getElementById(
                "wl-cookie-accept"
            );
            const necessaryButton = document.getElementById(
                "wl-cookie-necessary"
            );

            if (
                !endpoint
                || !acceptButton
                || !necessaryButton
            ) {
                return;
            }

            let saving = false;
            const initialChoice = getCookie(
                CONSENT_COOKIE
            );

            function showBanner(isEditing) {
                banner.hidden = false;

                banner.classList.toggle(
                    "is-editing",
                    Boolean(isEditing)
                );

                requestAnimationFrame(
                    function () {
                        banner.classList.add(
                            "is-visible"
                        );
                    }
                );
            }

            function hideBanner() {
                banner.classList.add(
                    "is-leaving"
                );
                banner.classList.remove(
                    "is-visible"
                );

                window.setTimeout(
                    function () {
                        banner.hidden = true;
                        banner.classList.remove(
                            "is-leaving"
                        );
                    },
                    240
                );
            }

            async function saveChoice(choice) {
                if (
                    saving
                    || !VALID_CHOICES.has(choice)
                ) {
                    return;
                }

                saving = true;
                acceptButton.disabled = true;
                necessaryButton.disabled = true;

                let serverSaved = false;

                try {
                    const response = await fetch(
                        endpoint,
                        {
                            method: "POST",
                            credentials: "same-origin",
                            headers: {
                                "Content-Type":
                                    "application/json",
                                "X-Requested-With":
                                    "XMLHttpRequest"
                            },
                            body: JSON.stringify({
                                choice: choice,
                                path:
                                    window.location.pathname,
                                referrer:
                                    document.referrer || ""
                            })
                        }
                    );

                    if (!response.ok) {
                        throw new Error(
                            "Consent request failed"
                        );
                    }

                    serverSaved = true;
                } catch (error) {
                    // Preserve the user's preference in the browser.
                    // First-party server analytics will still not begin
                    // unless the server successfully creates its
                    // HttpOnly visitor identifier.
                    setFallbackPreference(choice);
                }

                hideBanner();

                acceptButton.disabled = false;
                necessaryButton.disabled = false;
                saving = false;

                const changedExistingChoice = (
                    VALID_CHOICES.has(initialChoice)
                    && initialChoice !== choice
                );

                // Reload when an existing preference changes so
                // Google Analytics / Clarity start or stop immediately.
                if (
                    serverSaved
                    && changedExistingChoice
                ) {
                    window.setTimeout(
                        function () {
                            window.location.reload();
                        },
                        270
                    );
                }
            }

            acceptButton.addEventListener(
                "click",
                function () {
                    saveChoice("analytics");
                }
            );

            necessaryButton.addEventListener(
                "click",
                function () {
                    saveChoice("necessary");
                }
            );

            document.addEventListener(
                "click",
                function (event) {
                    const trigger = event.target.closest(
                        "[data-wl-cookie-settings]"
                    );

                    if (!trigger) {
                        return;
                    }

                    event.preventDefault();
                    showBanner(true);
                }
            );

            if (
                !VALID_CHOICES.has(initialChoice)
            ) {
                window.setTimeout(
                    function () {
                        showBanner(false);
                    },
                    520
                );
            }
        }
    );
})();
