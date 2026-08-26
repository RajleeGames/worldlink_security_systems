(() => {
    "use strict";

    document.documentElement.classList.add("js");

    const reduceMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    const revealSelectors = [
        ".privacy-hero__content",
        ".privacy-hero__quickbar",
        ".privacy-sidebar",
        ".privacy-policy__section",
        ".privacy-footer-note__panel"
    ];

    const revealItems = [];

    revealSelectors.forEach((selector) => {
        document.querySelectorAll(selector).forEach((item, index) => {
            item.classList.add("privacy-reveal");
            item.style.setProperty(
                "--privacy-delay",
                `${Math.min(index, 5) * 55}ms`
            );
            revealItems.push(item);
        });
    });

    if (
        reduceMotion.matches ||
        !("IntersectionObserver" in window)
    ) {
        revealItems.forEach((item) => item.classList.add("is-visible"));
    } else {
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                });
            },
            {
                threshold: 0.08,
                rootMargin: "0px 0px -8% 0px"
            }
        );

        revealItems.forEach((item) => revealObserver.observe(item));
    }

    const navLinks = Array.from(
        document.querySelectorAll(".privacy-nav a[href^='#']")
    );

    const sections = navLinks
        .map((link) => {
            const target = document.querySelector(link.getAttribute("href"));
            return target ? { link, target } : null;
        })
        .filter(Boolean);

    if (sections.length && "IntersectionObserver" in window) {
        const sectionObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;

                    navLinks.forEach((link) => link.classList.remove("is-active"));

                    const match = sections.find(
                        (item) => item.target === entry.target
                    );

                    match?.link.classList.add("is-active");
                });
            },
            {
                rootMargin: "-25% 0px -60% 0px",
                threshold: 0
            }
        );

        sections.forEach((item) => sectionObserver.observe(item.target));
    }

    const canvas = document.querySelector("[data-privacy-network]");
    const hero = document.querySelector(".privacy-hero");

    if (!canvas || !hero) return;

    const context = canvas.getContext("2d", { alpha: true });
    if (!context) return;

    let width = 0;
    let height = 0;
    let points = [];
    let frame = 0;
    let lastFrame = 0;
    let heroVisible = true;
    let pageVisible = !document.hidden;
    let resizeTimer = 0;

    const frameInterval = 1000 / 30;

    const pointCount = () => {
        if (window.innerWidth <= 640) return 11;
        if (window.innerWidth <= 900) return 15;
        return 22;
    };

    const buildPoints = () => {
        points = Array.from(
            { length: pointCount() },
            (_, index) => ({
                x: width * (0.49 + Math.random() * 0.49),
                y: height * (0.06 + Math.random() * 0.87),
                vx: (Math.random() - 0.5) * 0.1,
                vy: (Math.random() - 0.5) * 0.1,
                radius: index % 7 === 0 ? 4 : 2.1,
                blue: index % 6 === 0,
                green: index % 11 === 0
            })
        );
    };

    const resize = () => {
        const rect = hero.getBoundingClientRect();
        const ratio = Math.min(window.devicePixelRatio || 1, 1.5);

        width = Math.max(1, Math.round(rect.width));
        height = Math.max(1, Math.round(rect.height));

        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);
        canvas.style.width = `${width}px`;
        canvas.style.height = `${height}px`;

        context.setTransform(ratio, 0, 0, ratio, 0, 0);

        buildPoints();
        draw();
    };

    const draw = () => {
        context.clearRect(0, 0, width, height);

        const maxDistance = window.innerWidth <= 900 ? 145 : 185;
        const maxDistanceSquared = maxDistance * maxDistance;

        for (let i = 0; i < points.length; i += 1) {
            const first = points[i];

            for (let j = i + 1; j < points.length; j += 1) {
                const second = points[j];
                const dx = first.x - second.x;
                const dy = first.y - second.y;
                const distanceSquared = dx * dx + dy * dy;

                if (distanceSquared > maxDistanceSquared) continue;

                const distance = Math.sqrt(distanceSquared);
                const alpha = 0.26 * (1 - distance / maxDistance);

                context.beginPath();
                context.moveTo(first.x, first.y);
                context.lineTo(second.x, second.y);
                context.lineWidth = 1;
                context.strokeStyle = `rgba(73, 155, 190, ${alpha})`;
                context.stroke();
            }
        }

        points.forEach((point) => {
            context.beginPath();
            context.arc(point.x, point.y, point.radius, 0, Math.PI * 2);

            if (point.green) {
                context.fillStyle = "rgba(70, 175, 116, 0.78)";
            } else if (point.blue) {
                context.fillStyle = "rgba(21, 155, 215, 0.92)";
            } else {
                context.fillStyle = "rgba(79, 124, 145, 0.55)";
            }

            context.fill();
        });
    };

    const update = () => {
        points.forEach((point) => {
            point.x += point.vx;
            point.y += point.vy;

            const minX = width * 0.47;
            const maxX = width - 10;
            const minY = 10;
            const maxY = height - 10;

            if (point.x < minX || point.x > maxX) point.vx *= -1;
            if (point.y < minY || point.y > maxY) point.vy *= -1;

            point.x = Math.max(minX, Math.min(maxX, point.x));
            point.y = Math.max(minY, Math.min(maxY, point.y));
        });
    };

    const animate = (timestamp) => {
        frame = 0;

        if (reduceMotion.matches || !heroVisible || !pageVisible) return;

        if (timestamp - lastFrame >= frameInterval) {
            lastFrame = timestamp;
            update();
            draw();
        }

        frame = requestAnimationFrame(animate);
    };

    const start = () => {
        if (frame || reduceMotion.matches || !heroVisible || !pageVisible) return;
        frame = requestAnimationFrame(animate);
    };

    const stop = () => {
        if (!frame) return;
        cancelAnimationFrame(frame);
        frame = 0;
    };

    if ("IntersectionObserver" in window) {
        const heroObserver = new IntersectionObserver(
            (entries) => {
                heroVisible = Boolean(entries[0]?.isIntersecting);
                heroVisible ? start() : stop();
            },
            { threshold: 0.02 }
        );

        heroObserver.observe(hero);
    }

    document.addEventListener("visibilitychange", () => {
        pageVisible = !document.hidden;
        pageVisible ? start() : stop();
    });

    window.addEventListener(
        "resize",
        () => {
            window.clearTimeout(resizeTimer);
            resizeTimer = window.setTimeout(() => {
                resize();
                start();
            }, 120);
        },
        { passive: true }
    );

    resize();
    start();
})();
