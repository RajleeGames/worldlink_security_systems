(() => {
    "use strict";

    document.documentElement.classList.add("js");

    const reduceMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );


    /* =========================================================
       REVEALS
       ========================================================= */

    const revealSelectors = [
        ".enquiry-success__mark",
        ".enquiry-success__eyebrow",
        ".enquiry-success h1",
        ".enquiry-success__intro",
        ".enquiry-success__reference",
        ".enquiry-success__actions",
        ".enquiry-success__next",
        ".enquiry-success__quickbar"
    ];

    const revealItems = [];

    revealSelectors.forEach((selector, index) => {
        document.querySelectorAll(selector).forEach((item) => {
            item.classList.add("enquiry-success-reveal");

            item.style.setProperty(
                "--enquiry-success-delay",
                `${Math.min(index, 6) * 65}ms`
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
                threshold: 0.08,
                rootMargin: "0px 0px -5% 0px"
            }
        );

        revealItems.forEach((item) => {
            observer.observe(item);
        });
    }


    /* =========================================================
       LIGHTWEIGHT NETWORK
       ========================================================= */

    const canvas =
        document.querySelector("[data-enquiry-success-network]");

    const section =
        document.querySelector(".enquiry-success");

    if (!canvas || !section) {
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
    let frame = 0;
    let lastFrame = 0;
    let sectionVisible = true;
    let pageVisible = !document.hidden;
    let resizeTimer = 0;

    const frameInterval = 1000 / 30;


    const pointCount = () => {
        if (window.innerWidth <= 640) {
            return 11;
        }

        if (window.innerWidth <= 960) {
            return 15;
        }

        return 22;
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
                        0.48 +
                        Math.random() * 0.5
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
                    ) * 0.1,

                vy:
                    (
                        Math.random() - 0.5
                    ) * 0.1,

                radius:
                    index % 7 === 0
                        ? 4
                        : 2.1,

                blue:
                    index % 6 === 0,

                green:
                    index % 10 === 0
            })
        );
    };


    const resize = () => {
        const rect =
            section.getBoundingClientRect();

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
            window.innerWidth <= 960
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
                    0.25 *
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
                    "rgba(47, 156, 103, 0.8)";
            } else if (point.blue) {
                context.fillStyle =
                    "rgba(21, 155, 215, 0.92)";
            } else {
                context.fillStyle =
                    "rgba(79, 124, 145, 0.54)";
            }

            context.fill();
        });
    };


    const update = () => {
        points.forEach((point) => {
            point.x += point.vx;
            point.y += point.vy;

            const minX =
                width * 0.46;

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
        });
    };


    const animate = (timestamp) => {
        frame = 0;

        if (
            reduceMotion.matches ||
            !sectionVisible ||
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

        frame =
            requestAnimationFrame(
                animate
            );
    };


    const start = () => {
        if (
            frame ||
            reduceMotion.matches ||
            !sectionVisible ||
            !pageVisible
        ) {
            return;
        }

        frame =
            requestAnimationFrame(
                animate
            );
    };


    const stop = () => {
        if (!frame) {
            return;
        }

        cancelAnimationFrame(frame);
        frame = 0;
    };


    if (
        "IntersectionObserver" in window
    ) {
        const sectionObserver =
            new IntersectionObserver(
                (entries) => {
                    sectionVisible =
                        Boolean(
                            entries[0]
                                ?.isIntersecting
                        );

                    if (sectionVisible) {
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
})();
