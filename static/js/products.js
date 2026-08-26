(() => {
    "use strict";

    document.documentElement.classList.add("js");

    const reduceMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );


    /* =========================================================
       SCROLL REVEALS
       ========================================================= */

    const revealSelectors = [
        ".software-hero__content",
        ".software-hero__quickbar",
        ".software-catalogue__heading",
        ".software-card",
        ".software-empty",
        ".software-custom__inner",
        ".software-detail-hero__content",
        ".software-detail-hero__media",
        ".software-detail-quickbar",
        ".software-detail-overview__heading",
        ".software-detail-copy",
        ".software-detail-list",
        ".software-detail-heading",
        ".software-feature-grid article",
        ".software-detail-support__copy",
        ".software-gallery figure",
        ".software-detail-cta__panel"
    ];

    const revealItems = [];

    revealSelectors.forEach((selector) => {
        document.querySelectorAll(selector).forEach((item, index) => {
            item.classList.add("software-reveal");

            item.style.setProperty(
                "--software-reveal-delay",
                `${Math.min(index, 5) * 55}ms`
            );

            revealItems.push(item);
        });
    });


    if (
        reduceMotion.matches ||
        !("IntersectionObserver" in window)
    ) {
        revealItems.forEach((item) => {
            item.classList.add("is-visible");
        });
    } else {
        const observer = new IntersectionObserver(
            (entries, currentObserver) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) {
                        return;
                    }

                    entry.target.classList.add("is-visible");
                    currentObserver.unobserve(entry.target);
                });
            },
            {
                rootMargin: "0px 0px -8% 0px",
                threshold: 0.08
            }
        );

        revealItems.forEach((item) => {
            observer.observe(item);
        });
    }


    /* =========================================================
       LIGHTWEIGHT NETWORK CANVAS
       ========================================================= */

    const canvases = Array.from(
        document.querySelectorAll("[data-software-network]")
    );

    canvases.forEach((canvas) => {
        const hero =
            canvas.closest(".software-hero") ||
            canvas.closest(".software-detail-hero");

        if (!hero) {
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
        let heroVisible = true;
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
                {
                    length: pointCount()
                },
                (_, index) => ({
                    x:
                        width *
                        (
                            0.49 +
                            Math.random() * 0.49
                        ),

                    y:
                        height *
                        (
                            0.06 +
                            Math.random() * 0.87
                        ),

                    vx:
                        (
                            Math.random() - 0.5
                        ) * 0.11,

                    vy:
                        (
                            Math.random() - 0.5
                        ) * 0.11,

                    radius:
                        index % 7 === 0
                            ? 4
                            : index % 3 === 0
                                ? 2.8
                                : 2,

                    blue:
                        index % 6 === 0,

                    green:
                        index % 11 === 0
                })
            );
        };


        const resize = () => {
            const rect = hero.getBoundingClientRect();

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
                Math.round(rect.height)
            );

            canvas.width = Math.round(
                width * ratio
            );

            canvas.height = Math.round(
                height * ratio
            );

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
            context.clearRect(
                0,
                0,
                width,
                height
            );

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
                        0.27 *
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
                        `rgba(73, 155, 190, ${alpha})`;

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
                        "rgba(70, 175, 116, 0.8)";
                } else if (point.blue) {
                    context.fillStyle =
                        "rgba(21, 155, 215, 0.92)";
                } else {
                    context.fillStyle =
                        "rgba(79, 124, 145, 0.56)";
                }

                context.fill();
            });
        };


        const update = () => {
            points.forEach((point) => {
                point.x += point.vx;
                point.y += point.vy;

                const minX =
                    width * 0.47;

                const maxX =
                    width - 10;

                const minY = 10;
                const maxY =
                    height - 10;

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
        };


        const animate = (timestamp) => {
            animationFrame = 0;

            if (
                reduceMotion.matches ||
                !heroVisible ||
                !pageVisible
            ) {
                return;
            }

            if (
                timestamp - lastFrame >=
                frameInterval
            ) {
                lastFrame = timestamp;

                update();
                draw();
            }

            animationFrame =
                requestAnimationFrame(
                    animate
                );
        };


        const start = () => {
            if (
                animationFrame ||
                reduceMotion.matches ||
                !heroVisible ||
                !pageVisible
            ) {
                return;
            }

            animationFrame =
                requestAnimationFrame(
                    animate
                );
        };


        const stop = () => {
            if (!animationFrame) {
                return;
            }

            cancelAnimationFrame(
                animationFrame
            );

            animationFrame = 0;
        };


        if (
            "IntersectionObserver" in window
        ) {
            const heroObserver =
                new IntersectionObserver(
                    (entries) => {
                        heroVisible =
                            Boolean(
                                entries[0]
                                    ?.isIntersecting
                            );

                        if (heroVisible) {
                            start();
                        } else {
                            stop();
                        }
                    },
                    {
                        threshold: 0.02
                    }
                );

            heroObserver.observe(hero);
        }


        document.addEventListener(
            "visibilitychange",
            () => {
                pageVisible =
                    !document.hidden;

                if (pageVisible) {
                    start();
                } else {
                    stop();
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
                            resize();
                            start();
                        },
                        120
                    );
            },
            {
                passive: true
            }
        );


        resize();
        start();
    });


    /* =========================================================
       PRODUCT GALLERY LIGHTBOX
       Only runs on detail pages that actually have a gallery.
       ========================================================= */

    const lightbox =
        document.querySelector("[data-product-lightbox]");

    if (lightbox) {
        const lightboxImage =
            lightbox.querySelector("[data-product-lightbox-image]");

        const galleryButtons =
            Array.from(
                document.querySelectorAll(
                    "[data-product-gallery-image]"
                )
            );

        const closeButtons =
            Array.from(
                lightbox.querySelectorAll(
                    "[data-product-lightbox-close]"
                )
            );

        let lastTrigger = null;


        const closeLightbox = () => {
            lightbox.hidden = true;
            lightbox.setAttribute(
                "aria-hidden",
                "true"
            );

            document.body.style.overflow = "";

            if (lightboxImage) {
                lightboxImage.src = "";
                lightboxImage.alt = "";
            }

            lastTrigger?.focus();
        };


        const openLightbox = (button) => {
            if (!lightboxImage) {
                return;
            }

            lastTrigger = button;

            lightboxImage.src =
                button.dataset.productGalleryImage || "";

            lightboxImage.alt =
                button.dataset.productGalleryAlt || "";

            lightbox.hidden = false;

            lightbox.setAttribute(
                "aria-hidden",
                "false"
            );

            document.body.style.overflow = "hidden";

            const closeButton =
                lightbox.querySelector(
                    ".software-lightbox__close"
                );

            closeButton?.focus();
        };


        galleryButtons.forEach((button) => {
            button.addEventListener(
                "click",
                () => openLightbox(button)
            );
        });


        closeButtons.forEach((button) => {
            button.addEventListener(
                "click",
                closeLightbox
            );
        });


        document.addEventListener(
            "keydown",
            (event) => {
                if (
                    event.key === "Escape" &&
                    !lightbox.hidden
                ) {
                    closeLightbox();
                }
            }
        );
    }
})();
