(() => {
    "use strict";

    const root = document.documentElement;
    root.classList.add("js");

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    /* =========================================================
       SCROLL REVEALS
       Only handles the Insights page.
       It does NOT touch header/menu/search/loader/WhatsApp.
       ========================================================= */

    const revealSelectors = [
        ".insights-hero__content",
        ".insights-index__toolbar",
        ".insight-page-card",
        ".insight-empty-state",
        ".insights-cta__panel",
        ".insight-detail-hero__inner",
        ".insight-detail-cover__frame",
        ".insight-detail-content",
        ".insight-detail-aside",
        ".insight-detail-back a"
    ];

    const revealItems = [];

    revealSelectors.forEach((selector) => {
        document.querySelectorAll(selector).forEach((item, index) => {
            item.classList.add("insights-reveal");
            item.style.setProperty(
                "--insights-reveal-delay",
                `${Math.min(index, 5) * 55}ms`
            );
            revealItems.push(item);
        });
    });

    const showItem = (item) => {
        item.classList.add("is-visible");
    };

    if (
        reducedMotion.matches ||
        !("IntersectionObserver" in window)
    ) {
        revealItems.forEach(showItem);
    } else {
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) {
                        return;
                    }

                    showItem(entry.target);
                    observer.unobserve(entry.target);
                });
            },
            {
                rootMargin: "0px 0px -8% 0px",
                threshold: 0.08
            }
        );

        revealItems.forEach((item) => {
            revealObserver.observe(item);
        });
    }

    /* =========================================================
       LIGHTWEIGHT MOVING NETWORK
       Same visual language as homepage but independent code.
       Capped at ~30 FPS and pauses off-screen.
       ========================================================= */

    const canvases = Array.from(
        document.querySelectorAll("[data-insights-network]")
    );

    canvases.forEach((canvas) => {
        const section = canvas.parentElement;

        if (!section) {
            return;
        }

        const context = canvas.getContext("2d", {
            alpha: true
        });

        if (!context) {
            return;
        }

        let width = 0;
        let height = 0;
        let points = [];
        let animationFrame = 0;
        let lastFrame = 0;
        let visible = true;
        let pageVisible = !document.hidden;
        let resizeTimer = 0;

        const frameInterval = 1000 / 30;

        const pointCount = () => {
            if (window.innerWidth <= 640) {
                return 12;
            }

            if (window.innerWidth <= 900) {
                return 16;
            }

            return 24;
        };

        const buildPoints = () => {
            points = Array.from(
                { length: pointCount() },
                (_, index) => ({
                    x: width * (0.5 + Math.random() * 0.48),
                    y: height * (0.06 + Math.random() * 0.88),
                    vx: (Math.random() - 0.5) * 0.11,
                    vy: (Math.random() - 0.5) * 0.11,
                    radius:
                        index % 7 === 0
                            ? 4
                            : index % 3 === 0
                                ? 2.8
                                : 2,
                    blue: index % 6 === 0,
                    green: index % 11 === 0
                })
            );
        };

        const resize = () => {
            const rect = section.getBoundingClientRect();
            const ratio = Math.min(
                window.devicePixelRatio || 1,
                1.5
            );

            width = Math.max(1, Math.round(rect.width));
            height = Math.max(1, Math.round(rect.height));

            canvas.width = Math.round(width * ratio);
            canvas.height = Math.round(height * ratio);
            canvas.style.width = `${width}px`;
            canvas.style.height = `${height}px`;

            context.setTransform(
                ratio,
                0,
                0,
                ratio,
                0,
                0
            );

            buildPoints();
            draw();
        };

        const draw = () => {
            context.clearRect(0, 0, width, height);

            const maxDistance =
                window.innerWidth <= 900
                    ? 145
                    : 185;

            const maxDistanceSquared =
                maxDistance * maxDistance;

            for (
                let firstIndex = 0;
                firstIndex < points.length;
                firstIndex += 1
            ) {
                const firstPoint = points[firstIndex];

                for (
                    let secondIndex = firstIndex + 1;
                    secondIndex < points.length;
                    secondIndex += 1
                ) {
                    const secondPoint = points[secondIndex];
                    const deltaX = firstPoint.x - secondPoint.x;
                    const deltaY = firstPoint.y - secondPoint.y;
                    const distanceSquared =
                        deltaX * deltaX + deltaY * deltaY;

                    if (distanceSquared > maxDistanceSquared) {
                        continue;
                    }

                    const distance = Math.sqrt(distanceSquared);
                    const opacity =
                        0.27 * (1 - distance / maxDistance);

                    context.beginPath();
                    context.moveTo(firstPoint.x, firstPoint.y);
                    context.lineTo(secondPoint.x, secondPoint.y);
                    context.lineWidth = 1;
                    context.strokeStyle =
                        `rgba(73, 155, 190, ${opacity})`;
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
                        "rgba(70, 175, 116, 0.80)";
                } else if (point.blue) {
                    context.fillStyle =
                        "rgba(21, 155, 215, 0.92)";
                } else {
                    context.fillStyle =
                        "rgba(79, 124, 145, 0.55)";
                }

                context.fill();
            });
        };

        const update = () => {
            const minX = width * 0.48;
            const maxX = width - 10;
            const minY = 10;
            const maxY = height - 10;

            points.forEach((point) => {
                point.x += point.vx;
                point.y += point.vy;

                if (point.x < minX || point.x > maxX) {
                    point.vx *= -1;
                }

                if (point.y < minY || point.y > maxY) {
                    point.vy *= -1;
                }

                point.x = Math.max(minX, Math.min(maxX, point.x));
                point.y = Math.max(minY, Math.min(maxY, point.y));
            });
        };

        const animate = (timestamp) => {
            animationFrame = 0;

            if (
                reducedMotion.matches ||
                !visible ||
                !pageVisible
            ) {
                return;
            }

            if (timestamp - lastFrame >= frameInterval) {
                lastFrame = timestamp;
                update();
                draw();
            }

            animationFrame = requestAnimationFrame(animate);
        };

        const start = () => {
            if (
                animationFrame ||
                reducedMotion.matches ||
                !visible ||
                !pageVisible
            ) {
                return;
            }

            animationFrame = requestAnimationFrame(animate);
        };

        const stop = () => {
            if (!animationFrame) {
                return;
            }

            cancelAnimationFrame(animationFrame);
            animationFrame = 0;
        };

        if ("IntersectionObserver" in window) {
            const sectionObserver = new IntersectionObserver(
                (entries) => {
                    visible = Boolean(entries[0]?.isIntersecting);

                    if (visible) {
                        start();
                    } else {
                        stop();
                    }
                },
                {
                    threshold: 0.02
                }
            );

            sectionObserver.observe(section);
        }

        document.addEventListener("visibilitychange", () => {
            pageVisible = !document.hidden;

            if (pageVisible) {
                start();
            } else {
                stop();
            }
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
            {
                passive: true
            }
        );

        resize();
        start();
    });
})();
