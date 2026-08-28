(() => {
    "use strict";

    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    /* ---------------------------------------------------------
       Scroll reveal
       --------------------------------------------------------- */
    const revealItems = [...document.querySelectorAll("[data-shop-reveal]")];

    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
        revealItems.forEach((item) => item.classList.add("is-visible"));
    } else {
        const observer = new IntersectionObserver(
            (entries, obs) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;

                    entry.target.classList.add("is-visible");
                    obs.unobserve(entry.target);
                });
            },
            {
                threshold: 0.12,
                rootMargin: "0px 0px -50px 0px",
            }
        );

        revealItems.forEach((item) => observer.observe(item));
    }

    /* ---------------------------------------------------------
       Product detail gallery
       --------------------------------------------------------- */
    const mainImage = document.querySelector("[data-gallery-main]");
    const thumbs = [...document.querySelectorAll("[data-gallery-thumb]")];

    if (mainImage && thumbs.length) {
        thumbs.forEach((button) => {
            button.addEventListener("click", () => {
                const src = button.dataset.galleryThumb;
                const alt = button.dataset.galleryAlt || "";

                if (!src) return;

                mainImage.classList.add("is-switching");

                window.setTimeout(() => {
                    mainImage.src = src;
                    mainImage.alt = alt;
                    mainImage.classList.remove("is-switching");
                }, 110);

                thumbs.forEach((item) => item.classList.remove("is-active"));
                button.classList.add("is-active");
            });
        });
    }

    /* ---------------------------------------------------------
       Category horizontal navigator
       --------------------------------------------------------- */
    const categoryNav = document.querySelector("[data-category-nav]");
    const categoryScroll = document.querySelector("[data-category-scroll]");
    const categoryPrev = document.querySelector("[data-category-prev]");
    const categoryNext = document.querySelector("[data-category-next]");

    if (categoryNav && categoryScroll && categoryPrev && categoryNext) {
        const updateCategoryButtons = () => {
            const maxScroll =
                categoryScroll.scrollWidth - categoryScroll.clientWidth;

            const atStart = categoryScroll.scrollLeft <= 3;
            const atEnd = categoryScroll.scrollLeft >= maxScroll - 3;

            categoryPrev.disabled = atStart;
            categoryNext.disabled = atEnd || maxScroll <= 0;

            categoryNav.classList.toggle("is-at-start", atStart);
            categoryNav.classList.toggle("is-at-end", atEnd);
            categoryNav.classList.toggle("has-overflow", maxScroll > 3);
        };

        const scrollCategories = (direction) => {
            const amount = Math.max(
                280,
                Math.min(categoryScroll.clientWidth * 0.72, 620)
            );

            categoryScroll.scrollBy({
                left: direction * amount,
                behavior: prefersReducedMotion ? "auto" : "smooth",
            });
        };

        categoryPrev.addEventListener("click", () => scrollCategories(-1));
        categoryNext.addEventListener("click", () => scrollCategories(1));

        categoryScroll.addEventListener(
            "wheel",
            (event) => {
                const maxScroll =
                    categoryScroll.scrollWidth - categoryScroll.clientWidth;

                if (maxScroll <= 0) return;

                const movement =
                    Math.abs(event.deltaX) > Math.abs(event.deltaY)
                        ? event.deltaX
                        : event.deltaY;

                if (!movement) return;

                event.preventDefault();
                categoryScroll.scrollLeft += movement;
            },
            { passive: false }
        );

        categoryScroll.addEventListener("scroll", updateCategoryButtons, {
            passive: true,
        });

        window.addEventListener("resize", updateCategoryButtons);

        const activeCategory = categoryScroll.querySelector(".is-active");

        if (activeCategory) {
            window.requestAnimationFrame(() => {
                activeCategory.scrollIntoView({
                    behavior: "auto",
                    block: "nearest",
                    inline: "center",
                });
                updateCategoryButtons();
            });
        } else {
            updateCategoryButtons();
        }
    }

    /* ---------------------------------------------------------
       Mobile hardware Grid / List switch
       Grid is the default: two products per row.
       --------------------------------------------------------- */
    const productViewControl = document.querySelector(
        "[data-product-view-control]"
    );
    const productViewButtons = [
        ...document.querySelectorAll("[data-product-view]"),
    ];
    const productGrids = [
        ...document.querySelectorAll("[data-product-grid]"),
    ];

    if (
        productViewControl &&
        productViewButtons.length &&
        productGrids.length
    ) {
        const storageKey = "worldlink-catalog-product-view";

        const applyProductView = (view) => {
            const selectedView = view === "list" ? "list" : "grid";

            productGrids.forEach((grid) => {
                grid.classList.toggle(
                    "is-list-view",
                    selectedView === "list"
                );
            });

            productViewButtons.forEach((button) => {
                const active =
                    button.dataset.productView === selectedView;

                button.classList.toggle("is-active", active);
                button.setAttribute(
                    "aria-pressed",
                    active ? "true" : "false"
                );
            });

            try {
                window.localStorage.setItem(
                    storageKey,
                    selectedView
                );
            } catch (error) {
                /* Storage may be unavailable; layout still works. */
            }
        };

        let savedView = "grid";

        try {
            savedView =
                window.localStorage.getItem(storageKey) || "grid";
        } catch (error) {
            savedView = "grid";
        }

        applyProductView(savedView);

        productViewButtons.forEach((button) => {
            button.addEventListener("click", () => {
                applyProductView(button.dataset.productView);
            });
        });
    }

    /* ---------------------------------------------------------
       Network canvases
       Hero + lower light-blue sections share the WorldLink
       node language. Lower canvases also get a tiny scroll drift.
       --------------------------------------------------------- */
    const networkCanvases = [
        ...document.querySelectorAll("[data-shop-network]"),
    ];

    const networkScenes = [];

    const createNetworkScene = (networkCanvas, sceneIndex) => {
        const context = networkCanvas.getContext("2d");
        if (!context) return;

        let width = 0;
        let height = 0;
        let dpr = 1;
        let animationFrame = 0;
        let nodes = [];
        let links = [];
        let packets = [];

        const isHero = networkCanvas.classList.contains(
            "wl-shop-hero__network"
        );

        const nodeCountForWidth = () => {
            if (width < 600) return isHero ? 12 : 10;
            if (width < 1000) return isHero ? 17 : 14;
            return isHero ? 24 : 19;
        };

        const createScene = () => {
            const count = nodeCountForWidth();
            nodes = [];

            for (let index = 0; index < count; index += 1) {
                const rightBiased = isHero && index % 4 !== 0;
                const xRatio = rightBiased
                    ? 0.46 + Math.random() * 0.52
                    : 0.04 + Math.random() * 0.92;

                nodes.push({
                    x: xRatio * width,
                    y: (0.04 + Math.random() * 0.90) * height,
                    radius: Math.random() > 0.84 ? 3.8 : 2,
                    accent:
                        index % 10 === 0
                            ? "green"
                            : index % 5 === 0
                              ? "blue"
                              : "soft",
                });
            }

            links = [];

            nodes.forEach((node, index) => {
                const distances = nodes
                    .map((other, otherIndex) => ({
                        otherIndex,
                        distance: Math.hypot(
                            node.x - other.x,
                            node.y - other.y
                        ),
                    }))
                    .filter(
                        (item) =>
                            item.otherIndex !== index &&
                            item.distance < Math.max(
                                150,
                                width * (isHero ? 0.12 : 0.16)
                            )
                    )
                    .sort((a, b) => a.distance - b.distance)
                    .slice(0, 2);

                distances.forEach((item) => {
                    const a = Math.min(index, item.otherIndex);
                    const b = Math.max(index, item.otherIndex);

                    if (
                        !links.some(
                            (link) => link.a === a && link.b === b
                        )
                    ) {
                        links.push({ a, b });
                    }
                });
            });

            packets = links
                .filter((_, index) => index % (isHero ? 4 : 5) === 0)
                .slice(0, isHero ? 7 : 5)
                .map((link, index) => ({
                    link,
                    progress: ((index + sceneIndex) * 0.17) % 1,
                    speed: 0.000048 + index * 0.000004,
                }));
        };

        const resizeCanvas = () => {
            const rect = networkCanvas.getBoundingClientRect();

            width = Math.max(1, rect.width);
            height = Math.max(1, rect.height);
            dpr = Math.min(window.devicePixelRatio || 1, 2);

            networkCanvas.width = Math.round(width * dpr);
            networkCanvas.height = Math.round(height * dpr);

            context.setTransform(dpr, 0, 0, dpr, 0, 0);
            createScene();
        };

        const drawNode = (node) => {
            if (node.accent === "blue") {
                context.fillStyle = "rgba(22, 155, 213, .88)";
            } else if (node.accent === "green") {
                context.fillStyle = "rgba(61, 173, 123, .75)";
            } else {
                context.fillStyle = isHero
                    ? "rgba(74, 127, 154, .48)"
                    : "rgba(74, 127, 154, .34)";
            }

            context.beginPath();
            context.arc(node.x, node.y, node.radius, 0, Math.PI * 2);
            context.fill();
        };

        const draw = () => {
            context.clearRect(0, 0, width, height);
            context.lineWidth = 1;

            links.forEach((link) => {
                const start = nodes[link.a];
                const end = nodes[link.b];

                context.strokeStyle = isHero
                    ? "rgba(62, 151, 191, .14)"
                    : "rgba(62, 151, 191, .11)";

                context.beginPath();
                context.moveTo(start.x, start.y);
                context.lineTo(end.x, end.y);
                context.stroke();
            });

            nodes.forEach(drawNode);

            if (!prefersReducedMotion) {
                packets.forEach((packet) => {
                    packet.progress =
                        (packet.progress + packet.speed * 16.67) % 1;

                    const start = nodes[packet.link.a];
                    const end = nodes[packet.link.b];

                    const x =
                        start.x +
                        (end.x - start.x) * packet.progress;
                    const y =
                        start.y +
                        (end.y - start.y) * packet.progress;

                    context.fillStyle = "rgba(22, 155, 213, .92)";
                    context.beginPath();
                    context.arc(x, y, 2, 0, Math.PI * 2);
                    context.fill();
                });

                animationFrame = window.requestAnimationFrame(draw);
            }
        };

        resizeCanvas();

        if ("ResizeObserver" in window) {
            const resizeObserver = new ResizeObserver(resizeCanvas);
            resizeObserver.observe(networkCanvas);
        } else {
            window.addEventListener("resize", resizeCanvas);
        }

        draw();

        networkScenes.push({
            canvas: networkCanvas,
            resume() {
                if (!prefersReducedMotion && !animationFrame) {
                    animationFrame = window.requestAnimationFrame(draw);
                }
            },
            pause() {
                if (animationFrame) {
                    window.cancelAnimationFrame(animationFrame);
                    animationFrame = 0;
                }
            },
        });
    };

    networkCanvases.forEach(createNetworkScene);

    document.addEventListener("visibilitychange", () => {
        networkScenes.forEach((scene) => {
            if (document.hidden) {
                scene.pause();
            } else {
                scene.resume();
            }
        });
    });

    const parallaxCanvases = [
        ...document.querySelectorAll("[data-network-parallax]"),
    ];

    if (!prefersReducedMotion && parallaxCanvases.length) {
        let ticking = false;

        const updateParallax = () => {
            const viewportCenter = window.innerHeight / 2;

            parallaxCanvases.forEach((canvas) => {
                const section = canvas.parentElement;
                if (!section) return;

                const rect = section.getBoundingClientRect();
                const sectionCenter = rect.top + rect.height / 2;
                const distance = sectionCenter - viewportCenter;
                const shift = Math.max(
                    -18,
                    Math.min(18, distance * -0.022)
                );

                canvas.style.transform =
                    `translate3d(0, ${shift}px, 0)`;
            });

            ticking = false;
        };

        const requestUpdate = () => {
            if (ticking) return;
            ticking = true;
            window.requestAnimationFrame(updateParallax);
        };

        window.addEventListener("scroll", requestUpdate, {
            passive: true,
        });
        window.addEventListener("resize", requestUpdate);

        requestUpdate();
    }

})();
