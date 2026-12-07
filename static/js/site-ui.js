"use strict";

document.addEventListener("DOMContentLoaded", () => {
    setupHeaderScrollState();
    setupDesktopDropdowns();
    setupWorldLinkPremiumCategories();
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
    const dropdowns = [...document.querySelectorAll('[data-dropdown]')];
    const overlay = document.getElementById('site-nav-overlay');
    const desktop = matchMedia('(min-width: 961px)');
    const hover = matchMedia('(hover: hover) and (pointer: fine)');
    let active = null, pinned = false, timer = 0;
    const triggerOf = d => d?.querySelector('[data-dropdown-trigger]');
    const panelOf = d => d?.querySelector('[data-dropdown-panel]');
    const isOpen = d => !!d?.classList.contains('is-open');
    const blocked = () => !desktop.matches || document.body.classList.contains('search-is-open') || document.body.classList.contains('navigation-locked');
    function cancel() { clearTimeout(timer); timer = 0; }
    function overlayState(on) {
        document.body.classList.toggle('has-navigation-dropdown', on);
        if (overlay) {overlay.setAttribute('aria-hidden', String(!on)); overlay.tabIndex = -1;}
    }
    function closeAll({focus=false}={}) {
        cancel();
        const previous = active;
        dropdowns.forEach(d => {d.classList.remove('is-open');triggerOf(d)?.setAttribute('aria-expanded','false');const p=panelOf(d);if(p)p.hidden=true;});
        active=null;pinned=false;overlayState(false);
        if (focus && previous) triggerOf(previous)?.focus({preventScroll:true});
    }
    function open(d, pin=false) {
        if (blocked()) return;
        cancel();
        if (active === d && isOpen(d)) {pinned = pinned || pin; return;}
        closeAll();
        const p=panelOf(d), t=triggerOf(d); if(!p||!t)return;
        active=d;pinned=pin;p.hidden=false;
        void p.offsetWidth;
        d.classList.add('is-open');t.setAttribute('aria-expanded','true');overlayState(true);
    }
    function delayedClose(d) {
        cancel();
        if(pinned)return;
        timer=setTimeout(()=>{if(active===d&&!pinned&&!d.contains(document.activeElement))closeAll();},280);
    }
    for(const d of dropdowns) {
        const t=triggerOf(d),p=panelOf(d);if(!t||!p)continue;
        t.addEventListener('click', e=>{e.preventDefault();e.stopPropagation();if(active===d&&isOpen(d)&&pinned)closeAll();else open(d,true);});
        d.addEventListener('pointerenter', e=>{if(hover.matches&&e.pointerType==='mouse')open(d);});
        d.addEventListener('pointerleave', e=>{if(hover.matches&&e.pointerType==='mouse')delayedClose(d);});
        d.addEventListener('focusout', e=>{if(active===d&&!d.contains(e.relatedTarget))closeAll();});
        t.addEventListener('keydown', e=>{if(e.key==='ArrowDown'){e.preventDefault();open(d,true);(p.querySelector('[data-wl-category][tabindex="0"]') || p.querySelector('a[href]'))?.focus();}});
        p.addEventListener('click', e=>{if(e.target.closest('a'))closeAll();});
    }
    overlay?.addEventListener('click',()=>closeAll({focus:true}));
    document.addEventListener('click',e=>{if(!e.target.closest('[data-dropdown]'))closeAll();});
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&isOpen(active)){e.preventDefault();closeAll({focus:true});}});
    desktop.addEventListener('change',()=>closeAll());
    // Preserve the existing search and mobile code. Their open state always wins.
    document.addEventListener('wl:close-navigation',()=>closeAll());
    new MutationObserver(()=>{if(active&&(!isOpen(active)||blocked()))closeAll();}).observe(document.body,{attributes:true,attributeFilter:['class']});
}


/* =========================================================
   WORLDLINK MOBILE NAVIGATION
   ========================================================= */

function setupWorldLinkMobileNavigation() {
    const button = document.getElementById('wl-mobile-menu-button');
    const navigation = document.getElementById('wl-mobile-navigation');
    const overlay = document.getElementById('wl-mobile-navigation-overlay');
    if (!button || !navigation || !overlay) return;
    const closeButton = navigation.querySelector('[data-wl-nav-close]');
    const searchButton = navigation.querySelector('[data-wl-nav-search]');
    const searchTrigger = document.getElementById('wl-site-search-button');
    const groups = [...navigation.querySelectorAll('details')];
    const mobile = window.matchMedia('(max-width: 960px)');
    let closeTimer;
    let opened = false;
    const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function setState(value) {
        navigation.setAttribute('aria-hidden', String(!value));
        overlay.setAttribute('aria-hidden', 'true');
        overlay.tabIndex = -1;
        button.setAttribute('aria-expanded', String(value));
        button.setAttribute('aria-label', value ? (document.documentElement.lang === 'sw' ? 'Funga menyu' : 'Close navigation') : (document.documentElement.lang === 'sw' ? 'Fungua menyu' : 'Open navigation'));
        button.classList.toggle('is-open', value);
        document.body.classList.toggle('navigation-locked', value);
    }
    function openNavigation() {
        if (!mobile.matches || opened) return;
        clearTimeout(closeTimer);
        opened = true;
        document.dispatchEvent(new CustomEvent('wl:close-search', {detail:{immediate:true}}));
        navigation.hidden = overlay.hidden = false;
        navigation.inert = false;
        setState(true);
        void navigation.offsetWidth;
        navigation.classList.add('is-visible');
        overlay.classList.add('is-visible');
        closeButton?.focus({preventScroll:true});
    }
    function closeNavigation({immediate=false, returnFocus=false}={}) {
        if (!opened && navigation.hidden) return;
        opened = false;
        clearTimeout(closeTimer);
        if (returnFocus) button.focus({preventScroll:true});
        else if (navigation.contains(document.activeElement)) document.activeElement.blur();
        navigation.inert = true;
        setState(false);
        navigation.classList.remove('is-visible');
        overlay.classList.remove('is-visible');
        const finish = () => { if (!opened) navigation.hidden = overlay.hidden = true; };
        if (immediate || reduced()) finish();
        else closeTimer = setTimeout(finish, 260);
    }
    button.addEventListener('click', () => opened ? closeNavigation({returnFocus:true}) : openNavigation());
    closeButton?.addEventListener('click', () => closeNavigation({returnFocus:true}));
    overlay.addEventListener('click', () => closeNavigation({returnFocus:true}));
    searchButton?.addEventListener('click', () => {
        closeNavigation({immediate:true});
        searchTrigger?.click();
    });
    document.addEventListener('wl:close-navigation', () => closeNavigation({immediate:true}));
    navigation.addEventListener('click', event => { if (event.target.closest('a')) closeNavigation({immediate:true}); });
    groups.forEach(group => group.addEventListener('toggle', () => {
        if (group.open) groups.forEach(other => { if (other !== group) other.open = false; });
    }));
    document.addEventListener('keydown', event => {
        if (!opened) return;
        if (event.key === 'Escape') { event.preventDefault(); closeNavigation({returnFocus:true}); }
        if (event.key === 'Tab') {
            const focusable = [...navigation.querySelectorAll('a[href],button,summary')].filter(el => !el.disabled && el.getClientRects().length);
            const first = focusable[0], last = focusable.at(-1);
            if (!first) return;
            if (event.shiftKey && (document.activeElement === first || !navigation.contains(document.activeElement))) {event.preventDefault();last.focus();}
            else if (!event.shiftKey && (document.activeElement === last || !navigation.contains(document.activeElement))) {event.preventDefault();first.focus();}
        }
    });
    mobile.addEventListener('change', () => { if (!mobile.matches) closeNavigation({immediate:true}); });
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


/* WL_NAV_PREMIUM_V1 — progressive category switching, no new library. */
function setupWorldLinkPremiumCategories() {
    document.querySelectorAll('[data-wl-category-menu]').forEach(menu => {
        const rail = menu.querySelector('[data-wl-categories]');
        const buttons = [...menu.querySelectorAll('[data-wl-category]')];
        const panels = [...menu.querySelectorAll('[data-wl-category-panel]')];
        if (!rail || !buttons.length || buttons.length !== panels.length) return;
        rail.setAttribute('role', 'tablist');
        rail.setAttribute('aria-orientation', 'vertical');
        rail.setAttribute('aria-label', document.documentElement.lang === 'sw' ? 'Aina za huduma' : 'Service categories');
        function select(index, focus=false) {
            buttons.forEach((button, i) => {
                button.setAttribute('role', 'tab');
                button.setAttribute('aria-selected', String(i === index));
                button.tabIndex = i === index ? 0 : -1;
                panels[i].setAttribute('role', 'tabpanel');
                panels[i].setAttribute('aria-labelledby', button.id);
                panels[i].hidden = i !== index;
            });
            if (focus) buttons[index].focus({preventScroll:true});
        }
        buttons.forEach((button, i) => {
            button.addEventListener('click', () => select(i));
            button.addEventListener('keydown', event => {
                let next = i;
                if (event.key === 'ArrowDown') next = (i + 1) % buttons.length;
                else if (event.key === 'ArrowUp') next = (i - 1 + buttons.length) % buttons.length;
                else if (event.key === 'Home') next = 0;
                else if (event.key === 'End') next = buttons.length - 1;
                else return;
                event.preventDefault(); select(next, true);
            });
        });
        select(0); rail.hidden = false; menu.classList.add('wl-category-ready');
    });
    const header = document.getElementById('site-header');
    if (!header) return;
    let scheduled = false;
    const measure = () => {
        scheduled = false;
        header.style.setProperty('--wl-menu-space', Math.max(120, window.innerHeight - Math.max(0,header.getBoundingClientRect().bottom) - 12) + 'px');
    };
    const schedule = () => { if (!scheduled) {scheduled = true; requestAnimationFrame(measure);} };
    window.addEventListener('resize', schedule, {passive:true});
    window.addEventListener('scroll', schedule, {passive:true});
    if ('ResizeObserver' in window) new ResizeObserver(schedule).observe(header);
    header.addEventListener('pointerenter', schedule);
    header.addEventListener('focusin', schedule);
    header.addEventListener('click', schedule);
    measure();
}
