"use strict";

document.addEventListener("DOMContentLoaded", () => {
    setupWorldLinkLoader();
    setupWorldLinkSearch();
    setupDesktopDropdownHover();
});


/* =========================================================
   PAGE LOADER
   ========================================================= */

function setupWorldLinkLoader() {
    const loader = document.getElementById(
        "wl-page-loader"
    );

    if (!loader) {
        return;
    }

    const startedAt = performance.now();
    const minimumDuration = 350;
    let hasHidden = false;

    function hideLoader() {
        if (hasHidden) {
            return;
        }

        hasHidden = true;

        const elapsed =
            performance.now() - startedAt;

        const remaining = Math.max(
            0,
            minimumDuration - elapsed
        );

        window.setTimeout(() => {
            loader.classList.add("is-hidden");

            window.setTimeout(() => {
                loader.remove();
            }, 300);
        }, remaining);
    }

    if (document.readyState === "complete") {
        hideLoader();
    } else {
        window.addEventListener(
            "load",
            hideLoader,
            {
                once: true,
            }
        );
    }

    /*
     * Loader safety fallback.
     */
    window.setTimeout(hideLoader, 4000);
}


/* =========================================================
   PREMIUM WEBSITE SEARCH
   ========================================================= */

function setupWorldLinkSearch() {
    const openButton = document.getElementById(
        "wl-site-search-button"
    );

    const searchLayer = document.getElementById(
        "wl-site-search"
    );

    const input = document.getElementById(
        "wl-site-search-input"
    );

    const resultsContainer =
        document.getElementById(
            "wl-site-search-results"
        );

    const emptyState = document.getElementById(
        "wl-site-search-empty"
    );

    const resultCount = document.getElementById(
        "wl-search-count"
    );

    const resultTitle = document.getElementById(
        "wl-search-section-title"
    );

    const recentSection = document.getElementById(
        "wl-search-recent"
    );

    const recentItemsContainer =
        document.getElementById(
            "wl-search-recent-items"
        );

    const clearRecentButton =
        document.getElementById(
            "wl-search-clear-recent"
        );

    if (
        !openButton ||
        !searchLayer ||
        !input ||
        !resultsContainer ||
        !emptyState
    ) {
        return;
    }

    const closeButtons = Array.from(
        searchLayer.querySelectorAll(
            "[data-search-close]"
        )
    );

    const searchItems = Array.from(
        searchLayer.querySelectorAll(
            "[data-search-item]"
        )
    );

    const searchGroups = Array.from(
        searchLayer.querySelectorAll(
            "[data-search-group]"
        )
    );

    const searchChips = Array.from(
        searchLayer.querySelectorAll(
            "[data-search-chip]"
        )
    );

    const recentStorageKey =
        "worldlink_recent_searches";

    let selectedIndex = -1;
    let closeTimer = null;


    /* -----------------------------------------------------
       Text helpers
       ----------------------------------------------------- */

    function normalizeText(value) {
        return String(value || "")
            .toLowerCase()
            .replace(/\s+/g, " ")
            .trim();
    }

    function getQueryTokens(value) {
        return normalizeText(value)
            .split(" ")
            .filter(Boolean);
    }

    function getVisibleItems() {
        return searchItems.filter(
            (item) => !item.hidden
        );
    }


    /* -----------------------------------------------------
       Desktop dropdown cleanup
       ----------------------------------------------------- */

    function closeDesktopDropdowns() {
        document
            .querySelectorAll("[data-dropdown]")
            .forEach((dropdown) => {
                const trigger =
                    dropdown.querySelector(
                        "[data-dropdown-trigger]"
                    );

                const panel =
                    dropdown.querySelector(
                        "[data-dropdown-panel]"
                    );

                dropdown.classList.remove(
                    "is-open"
                );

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


    /* -----------------------------------------------------
       Recent searches
       ----------------------------------------------------- */

    function getRecentSearches() {
        try {
            const savedValue =
                window.localStorage.getItem(
                    recentStorageKey
                );

            const parsedValue = JSON.parse(
                savedValue || "[]"
            );

            return Array.isArray(parsedValue)
                ? parsedValue
                : [];
        } catch (error) {
            return [];
        }
    }

    function saveRecentSearches(searches) {
        try {
            window.localStorage.setItem(
                recentStorageKey,
                JSON.stringify(searches)
            );
        } catch (error) {
            /*
             * Local storage may be disabled.
             * Search remains functional.
             */
        }
    }

    function addRecentSearch(value) {
        const cleanedValue = String(value || "")
            .replace(/\s+/g, " ")
            .trim();

        if (!cleanedValue) {
            return;
        }

        const currentSearches =
            getRecentSearches();

        const withoutDuplicate =
            currentSearches.filter(
                (item) =>
                    normalizeText(item) !==
                    normalizeText(cleanedValue)
            );

        const updatedSearches = [
            cleanedValue,
            ...withoutDuplicate,
        ].slice(0, 5);

        saveRecentSearches(updatedSearches);
        renderRecentSearches();
    }

    function clearRecentSearches() {
        saveRecentSearches([]);
        renderRecentSearches();
    }

    function renderRecentSearches() {
        if (
            !recentSection ||
            !recentItemsContainer
        ) {
            return;
        }

        const searches = getRecentSearches();

        recentItemsContainer.replaceChildren();

        if (!searches.length) {
            recentSection.hidden = true;
            return;
        }

        searches.forEach((searchValue) => {
            const button =
                document.createElement("button");

            button.type = "button";
            button.textContent = searchValue;

            button.addEventListener(
                "click",
                () => {
                    input.value = searchValue;
                    filterResults();
                    input.focus();
                }
            );

            recentItemsContainer.appendChild(
                button
            );
        });

        recentSection.hidden = false;
    }


    /* -----------------------------------------------------
       Keyboard result selection
       ----------------------------------------------------- */

    function clearSelection() {
        searchItems.forEach((item) => {
            item.classList.remove(
                "is-selected"
            );
        });

        selectedIndex = -1;
    }

    function selectResult(index) {
        const visibleItems =
            getVisibleItems();

        if (!visibleItems.length) {
            clearSelection();
            return;
        }

        if (index < 0) {
            index = visibleItems.length - 1;
        }

        if (index >= visibleItems.length) {
            index = 0;
        }

        clearSelection();

        selectedIndex = index;

        const selectedItem =
            visibleItems[selectedIndex];

        selectedItem.classList.add(
            "is-selected"
        );

        selectedItem.scrollIntoView({
            behavior: "smooth",
            block: "nearest",
        });
    }


    /* -----------------------------------------------------
       Search filtering
       ----------------------------------------------------- */

    function filterResults() {
        const query = input.value.trim();
        const tokens = getQueryTokens(query);

        let visibleCount = 0;

        clearSelection();

        searchItems.forEach((item) => {
            const searchableText =
                normalizeText(
                    `${item.textContent} ${
                        item.dataset
                            .searchKeywords || ""
                    }`
                );

            const matches =
                tokens.length === 0 ||
                tokens.every((token) =>
                    searchableText.includes(token)
                );

            item.hidden = !matches;

            if (matches) {
                visibleCount += 1;
            }
        });

        searchGroups.forEach((group) => {
            const groupItems = Array.from(
                group.querySelectorAll(
                    "[data-search-item]"
                )
            );

            const hasVisibleItem =
                groupItems.some(
                    (item) => !item.hidden
                );

            group.hidden = !hasVisibleItem;
        });

        resultsContainer.hidden =
            visibleCount === 0;

        emptyState.hidden =
            visibleCount !== 0;

        if (resultTitle) {
            resultTitle.textContent = query
                ? "Search results"
                : "Explore WorldLink";
        }

        if (resultCount) {
            resultCount.textContent = query
                ? `${visibleCount} result${
                    visibleCount === 1 ? "" : "s"
                }`
                : "Services, software and company pages";
        }
    }


    /* -----------------------------------------------------
       Open and close
       ----------------------------------------------------- */

    function openSearch() {
        if (closeTimer) {
            window.clearTimeout(closeTimer);
            closeTimer = null;
        }

        closeDesktopDropdowns();

        searchLayer.hidden = false;

        searchLayer.setAttribute(
            "aria-hidden",
            "false"
        );

        /*
         * Force browser layout before animation.
         */
        void searchLayer.offsetWidth;

        searchLayer.classList.add(
            "is-visible"
        );

        openButton.setAttribute(
            "aria-expanded",
            "true"
        );

        document.body.classList.add(
            "search-is-open"
        );

        input.value = "";

        filterResults();
        renderRecentSearches();

        window.setTimeout(() => {
            input.focus();
        }, 90);
    }

    function closeSearch({
        returnFocus = false,
    } = {}) {
        searchLayer.classList.remove(
            "is-visible"
        );

        searchLayer.setAttribute(
            "aria-hidden",
            "true"
        );

        openButton.setAttribute(
            "aria-expanded",
            "false"
        );

        document.body.classList.remove(
            "search-is-open"
        );

        clearSelection();

        if (closeTimer) {
            window.clearTimeout(closeTimer);
        }

        closeTimer = window.setTimeout(() => {
            searchLayer.hidden = true;

            if (returnFocus) {
                openButton.focus();
            }
        }, 200);
    }


    /* -----------------------------------------------------
       Events
       ----------------------------------------------------- */

    openButton.addEventListener(
        "click",
        () => {
            if (
                searchLayer.classList.contains(
                    "is-visible"
                )
            ) {
                closeSearch({
                    returnFocus: true,
                });
            } else {
                openSearch();
            }
        }
    );

    closeButtons.forEach((button) => {
        button.addEventListener(
            "click",
            () => {
                closeSearch({
                    returnFocus: true,
                });
            }
        );
    });

    searchChips.forEach((chip) => {
        chip.addEventListener("click", () => {
            const searchValue =
                chip.dataset.searchChip || "";

            input.value = searchValue;

            filterResults();
            addRecentSearch(searchValue);

            input.focus();
        });
    });

    if (clearRecentButton) {
        clearRecentButton.addEventListener(
            "click",
            clearRecentSearches
        );
    }

    input.addEventListener(
        "input",
        filterResults
    );

    input.addEventListener(
        "keydown",
        (event) => {
            const visibleItems =
                getVisibleItems();

            if (event.key === "ArrowDown") {
                event.preventDefault();

                selectResult(
                    selectedIndex + 1
                );
            }

            if (event.key === "ArrowUp") {
                event.preventDefault();

                selectResult(
                    selectedIndex - 1
                );
            }

            if (event.key === "Enter") {
                const selectedItem =
                    visibleItems[selectedIndex] ||
                    visibleItems[0];

                if (!selectedItem) {
                    return;
                }

                event.preventDefault();

                const query =
                    input.value.trim();

                const resultName =
                    selectedItem
                        .querySelector("strong")
                        ?.textContent
                        ?.trim();

                addRecentSearch(
                    query || resultName
                );

                selectedItem.click();
            }
        }
    );

    searchItems.forEach((item) => {
        item.addEventListener(
            "click",
            () => {
                const query =
                    input.value.trim();

                const resultName =
                    item
                        .querySelector("strong")
                        ?.textContent
                        ?.trim();

                addRecentSearch(
                    query || resultName
                );
            }
        );
    });

    document.addEventListener(
        "keydown",
        (event) => {
            const target = event.target;

            const isTyping =
                target instanceof
                    HTMLInputElement ||
                target instanceof
                    HTMLTextAreaElement ||
                Boolean(target?.isContentEditable);

            const isSearchShortcut =
                (event.ctrlKey ||
                    event.metaKey) &&
                event.key.toLowerCase() === "k";

            if (isSearchShortcut) {
                event.preventDefault();
                openSearch();
                return;
            }

            if (
                event.key === "/" &&
                !isTyping
            ) {
                event.preventDefault();
                openSearch();
                return;
            }

            if (
                event.key === "Escape" &&
                searchLayer.classList.contains(
                    "is-visible"
                )
            ) {
                closeSearch({
                    returnFocus: true,
                });
            }
        }
    );

    renderRecentSearches();
}


/* =========================================================
   DESKTOP DROPDOWN HOVER
   Click still works through site-ui.js
   ========================================================= */

function setupDesktopDropdownHover() {
    const dropdowns = Array.from(
        document.querySelectorAll(
            "[data-dropdown]"
        )
    );

    if (!dropdowns.length) {
        return;
    }

    const desktopQuery =
        window.matchMedia(
            "(min-width: 921px)"
        );

    let closeTimer = null;

    function clearCloseTimer() {
        if (closeTimer) {
            window.clearTimeout(closeTimer);
            closeTimer = null;
        }
    }

    function closeDropdown(dropdown) {
        const trigger =
            dropdown.querySelector(
                "[data-dropdown-trigger]"
            );

        const panel =
            dropdown.querySelector(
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

        const anyDropdownOpen =
            dropdowns.some((item) =>
                item.classList.contains(
                    "is-open"
                )
            );

        if (!anyDropdownOpen) {
            document.body.classList.remove(
                "has-navigation-dropdown"
            );
        }
    }

    function closeAllExcept(
        activeDropdown
    ) {
        dropdowns.forEach((dropdown) => {
            if (
                dropdown !== activeDropdown
            ) {
                closeDropdown(dropdown);
            }
        });
    }

    function openDropdown(dropdown) {
        if (!desktopQuery.matches) {
            return;
        }

        clearCloseTimer();
        closeAllExcept(dropdown);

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

    function scheduleClose(dropdown) {
        clearCloseTimer();

        closeTimer = window.setTimeout(
            () => {
                closeDropdown(dropdown);
            },
            210
        );
    }

    dropdowns.forEach((dropdown) => {
        dropdown.addEventListener(
            "pointerenter",
            () => {
                openDropdown(dropdown);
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
    });

    desktopQuery.addEventListener(
        "change",
        () => {
            clearCloseTimer();

            dropdowns.forEach(
                closeDropdown
            );
        }
    );
}