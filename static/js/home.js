(() => {
    "use strict";

    const root = document.documentElement;
    root.classList.add("js");

    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    /* ---------------------------------------------------------
       Smooth reveal on scroll
       --------------------------------------------------------- */

    const revealGroups = [
        ".home-hero__content",
        ".home-hero__visual",
        ".home-hero__quickbar",
        ".home-certifications-section .section-heading",
        ".home-certification-marquee",
        ".home-partners__heading",
        ".home-partner-marquee",
        ".section-heading",
        ".home-service-grid",
        ".home-approach__intro",
        ".home-approach__list",
        ".home-product-grid",
        ".project-grid",
        ".home-testimonials-carousel",
        ".home-team-carousel",
        ".home-process",
        ".home-insight-grid",
        ".home-faq__intro",
        ".home-faq__list",
        ".home-final-cta__panel"
    ];

    const directChildren = (element) => Array.from(element.children);

    const buildRevealList = () => {
        const items = new Set();

        revealGroups.forEach((selector) => {
            document.querySelectorAll(selector).forEach((group) => {
                const children = directChildren(group).filter((child) => {
                    return child.matches(
                        "article, a, div, span, h1, h2, p, details, button"
                    );
                });

                if (children.length > 1) {
                    children.forEach((child, index) => {
                        child.style.setProperty(
                            "--wl-reveal-delay",
                            `${Math.min(index, 5) * 70}ms`
                        );
                        items.add(child);
                    });
                } else {
                    items.add(group);
                }
            });
        });

        document
            .querySelectorAll(".home-project-empty, [data-reveal-item]")
            .forEach((item) => items.add(item));

        return Array.from(items).filter((item) => !item.closest("[hidden]"));
    };

    const revealItems = buildRevealList();
    revealItems.forEach((item) => item.classList.add("wl-reveal"));

    const revealNow = (item) => item.classList.add("is-visible");

    if (prefersReducedMotion.matches || !("IntersectionObserver" in window)) {
        revealItems.forEach(revealNow);
    } else {
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    revealNow(entry.target);
                    observer.unobserve(entry.target);
                });
            },
            { rootMargin: "0px 0px -9% 0px", threshold: 0.08 }
        );

        revealItems.forEach((item) => revealObserver.observe(item));
    }

    /* ---------------------------------------------------------
       Hero network motion
       --------------------------------------------------------- */

    const canvas = document.querySelector("[data-network-canvas]");
    const hero = document.querySelector(".home-hero");

    if (canvas && hero) {
        const context = canvas.getContext("2d", { alpha: true });

        if (context) {
            let width = 0;
            let height = 0;
            let points = [];
            let animationFrame = 0;
            let heroVisible = true;
            let pageVisible = !document.hidden;
            let lastFrame = 0;
            let resizeTimer = 0;
            const frameInterval = 1000 / 30;
            const pixelRatio = () => Math.min(window.devicePixelRatio || 1, 1.5);

            const seededRandom = (() => {
                let seed = 27041996;
                return () => {
                    seed = (seed * 1664525 + 1013904223) % 4294967296;
                    return seed / 4294967296;
                };
            })();

            const pointCount = () => {
                if (window.innerWidth <= 640) return 14;
                if (window.innerWidth <= 900) return 18;
                return 25;
            };

            const createPoints = () => {
                const count = pointCount();
                points = Array.from({ length: count }, (_, index) => ({
                    x: width * (0.48 + seededRandom() * 0.5),
                    y: height * (0.08 + seededRandom() * 0.82),
                    vx: (seededRandom() - 0.5) * 0.12,
                    vy: (seededRandom() - 0.5) * 0.12,
                    radius: index % 7 === 0 ? 4.4 : index % 3 === 0 ? 3.1 : 2.1,
                    accent: index % 7 === 0,
                    green: index % 11 === 0
                }));
            };

            const resizeCanvas = () => {
                const rect = hero.getBoundingClientRect();
                const ratio = pixelRatio();
                width = Math.max(1, Math.round(rect.width));
                height = Math.max(1, Math.round(rect.height));
                canvas.width = Math.round(width * ratio);
                canvas.height = Math.round(height * ratio);
                canvas.style.width = `${width}px`;
                canvas.style.height = `${height}px`;
                context.setTransform(ratio, 0, 0, ratio, 0, 0);
                createPoints();
                drawNetwork();
            };

            const drawNetwork = () => {
                context.clearRect(0, 0, width, height);
                const maxDistance = window.innerWidth <= 900 ? 150 : 190;
                const maxDistanceSquared = maxDistance * maxDistance;

                for (let i = 0; i < points.length; i += 1) {
                    const a = points[i];
                    for (let j = i + 1; j < points.length; j += 1) {
                        const b = points[j];
                        const dx = a.x - b.x;
                        const dy = a.y - b.y;
                        const distanceSquared = dx * dx + dy * dy;
                        if (distanceSquared > maxDistanceSquared) continue;
                        const distance = Math.sqrt(distanceSquared);
                        const alpha = 0.34 * (1 - distance / maxDistance);
                        context.beginPath();
                        context.moveTo(a.x, a.y);
                        context.lineTo(b.x, b.y);
                        context.lineWidth = 1;
                        context.strokeStyle = `rgba(86, 170, 208, ${alpha})`;
                        context.stroke();
                    }
                }

                points.forEach((point) => {
                    context.beginPath();
                    context.arc(point.x, point.y, point.radius, 0, Math.PI * 2);
                    context.fillStyle = point.green
                        ? "rgba(69, 174, 117, 0.84)"
                        : point.accent
                            ? "rgba(20, 155, 215, 0.9)"
                            : "rgba(86, 127, 148, 0.58)";
                    context.fill();
                });
            };

            const updatePoints = () => {
                points.forEach((point) => {
                    point.x += point.vx;
                    point.y += point.vy;
                    const minX = width * 0.46;
                    const maxX = width - 8;
                    const minY = 8;
                    const maxY = height - 8;
                    if (point.x < minX || point.x > maxX) point.vx *= -1;
                    if (point.y < minY || point.y > maxY) point.vy *= -1;
                    point.x = Math.max(minX, Math.min(maxX, point.x));
                    point.y = Math.max(minY, Math.min(maxY, point.y));
                });
            };

            const animate = (timestamp) => {
                animationFrame = 0;
                if (!heroVisible || !pageVisible || prefersReducedMotion.matches) return;
                if (timestamp - lastFrame >= frameInterval) {
                    lastFrame = timestamp;
                    updatePoints();
                    drawNetwork();
                }
                animationFrame = requestAnimationFrame(animate);
            };

            const startAnimation = () => {
                if (animationFrame || !heroVisible || !pageVisible || prefersReducedMotion.matches) return;
                animationFrame = requestAnimationFrame(animate);
            };

            const stopAnimation = () => {
                if (!animationFrame) return;
                cancelAnimationFrame(animationFrame);
                animationFrame = 0;
            };

            if ("IntersectionObserver" in window) {
                const heroObserver = new IntersectionObserver((entries) => {
                    heroVisible = Boolean(entries[0]?.isIntersecting);
                    if (heroVisible) startAnimation();
                    else stopAnimation();
                }, { threshold: 0.02 });
                heroObserver.observe(hero);
            }

            document.addEventListener("visibilitychange", () => {
                pageVisible = !document.hidden;
                if (pageVisible) startAnimation();
                else stopAnimation();
            });

            window.addEventListener("resize", () => {
                window.clearTimeout(resizeTimer);
                resizeTimer = window.setTimeout(() => {
                    resizeCanvas();
                    startAnimation();
                }, 120);
            }, { passive: true });

            const handleMotionPreference = () => {
                if (prefersReducedMotion.matches) {
                    stopAnimation();
                    drawNetwork();
                } else {
                    startAnimation();
                }
            };

            if (typeof prefersReducedMotion.addEventListener === "function") {
                prefersReducedMotion.addEventListener("change", handleMotionPreference);
            }

            resizeCanvas();
            startAnimation();
        }
    }

    /* ---------------------------------------------------------
       Responsive carousel
       --------------------------------------------------------- */

    const carouselInstances = Array.from(document.querySelectorAll("[data-carousel]"));

    carouselInstances.forEach((carousel) => {
        const viewport = carousel.querySelector("[data-carousel-viewport]");
        const track = carousel.querySelector("[data-carousel-track]");
        const slides = Array.from(carousel.querySelectorAll("[data-carousel-slide]"));
        const section = carousel.closest("section") || carousel.parentElement;
        const prevButton = section?.querySelector("[data-carousel-prev]");
        const nextButton = section?.querySelector("[data-carousel-next]");
        if (!viewport || !track || !slides.length) return;

        const interval = Math.max(3200, Number.parseInt(carousel.dataset.interval || "4500", 10) || 4500);
        let currentIndex = 0;
        let autoplayTimer = 0;
        let isInteracting = false;
        let carouselVisible = true;
        let visibleCount = 1;

        const slideSpan = () => {
            const first = slides[0];
            if (!first) return viewport.clientWidth;
            const styles = window.getComputedStyle(track);
            const gap = Number.parseFloat(styles.columnGap || styles.gap || 0) || 0;
            return first.getBoundingClientRect().width + gap;
        };

        const refreshVisibleCount = () => {
            const span = slideSpan();
            visibleCount = Math.max(1, Math.round(viewport.clientWidth / Math.max(1, span)));
            const disabled = slides.length <= visibleCount;
            if (prevButton) prevButton.disabled = disabled;
            if (nextButton) nextButton.disabled = disabled;
            if (disabled) {
                viewport.scrollTo({ left: 0, behavior: "auto" });
                currentIndex = 0;
            } else if (currentIndex > slides.length - visibleCount) {
                currentIndex = Math.max(0, slides.length - visibleCount);
                goTo(currentIndex, "auto");
            }
        };

        const goTo = (index, behavior = "smooth") => {
            if (!slides.length) return;
            const maxIndex = Math.max(0, slides.length - visibleCount);
            currentIndex = index;
            if (currentIndex < 0) currentIndex = maxIndex;
            if (currentIndex > maxIndex) currentIndex = 0;
            const target = slides[currentIndex];
            viewport.scrollTo({
                left: target.offsetLeft,
                behavior: prefersReducedMotion.matches ? "auto" : behavior
            });
        };

        const stopAutoplay = () => {
            if (!autoplayTimer) return;
            window.clearInterval(autoplayTimer);
            autoplayTimer = 0;
        };

        const startAutoplay = () => {
            stopAutoplay();
            if (carousel.dataset.autoplay === "false" || slides.length <= visibleCount || prefersReducedMotion.matches || isInteracting || !carouselVisible || document.hidden) return;
            autoplayTimer = window.setInterval(() => {
                goTo(currentIndex + 1);
            }, interval);
        };

        const beginInteraction = () => {
            isInteracting = true;
            stopAutoplay();
        };

        const endInteraction = () => {
            isInteracting = false;
            startAutoplay();
        };

        prevButton?.addEventListener("click", () => {
            goTo(currentIndex - 1);
            startAutoplay();
        });

        nextButton?.addEventListener("click", () => {
            goTo(currentIndex + 1);
            startAutoplay();
        });

        viewport.addEventListener("scroll", () => {
            const span = Math.max(1, slideSpan());
            currentIndex = Math.round(viewport.scrollLeft / span);
        }, { passive: true });

        carousel.addEventListener("pointerenter", beginInteraction);
        carousel.addEventListener("pointerleave", endInteraction);
        carousel.addEventListener("focusin", beginInteraction);
        carousel.addEventListener("focusout", (event) => {
            if (!carousel.contains(event.relatedTarget)) endInteraction();
        });
        viewport.addEventListener("touchstart", beginInteraction, { passive: true });
        viewport.addEventListener("touchend", endInteraction, { passive: true });

        if ("IntersectionObserver" in window) {
            const observer = new IntersectionObserver((entries) => {
                carouselVisible = Boolean(entries[0]?.isIntersecting);
                if (carouselVisible) startAutoplay();
                else stopAutoplay();
            }, { threshold: 0.12 });
            observer.observe(carousel);
        }

        document.addEventListener("visibilitychange", () => {
            if (document.hidden) stopAutoplay();
            else startAutoplay();
        });

        const onResize = () => {
            refreshVisibleCount();
            startAutoplay();
        };

        window.addEventListener("resize", onResize, { passive: true });
        refreshVisibleCount();
        startAutoplay();
    });

    /* ---------------------------------------------------------
       Testimonial read more / read less
       --------------------------------------------------------- */

    const readMoreButtons = Array.from(document.querySelectorAll("[data-read-more]"));

    const refreshReadMoreButtons = () => {
        readMoreButtons.forEach((button) => {
            const card = button.closest(".home-testimonial-card");
            const quote = card?.querySelector("[data-expandable-text]");
            if (!card || !quote || card.classList.contains("is-expanded")) return;
            const isOverflowing = quote.scrollHeight > quote.clientHeight + 2;
            button.hidden = !isOverflowing;
        });
    };

    readMoreButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const card = button.closest(".home-testimonial-card");
            if (!card) return;
            const expanded = card.classList.toggle("is-expanded");
            button.textContent = expanded ? (document.documentElement.lang === "sw" ? "Soma kwa ufupi" : "Read less") : (document.documentElement.lang === "sw" ? "Soma zaidi" : "Read more");
            button.setAttribute("aria-expanded", String(expanded));
        });
    });

    requestAnimationFrame(refreshReadMoreButtons);
    window.addEventListener("resize", () => {
        window.clearTimeout(window.__wlReadMoreTimer);
        window.__wlReadMoreTimer = window.setTimeout(refreshReadMoreButtons, 140);
    }, { passive: true });

    /* ---------------------------------------------------------
       FAQ keep one open
       --------------------------------------------------------- */

    const faqItems = Array.from(document.querySelectorAll(".home-faq__item"));
    faqItems.forEach((item) => {
        item.addEventListener("toggle", () => {
            if (!item.open) return;
            faqItems.forEach((other) => {
                if (other !== item && other.open) other.open = false;
            });
        });
    });
})();
