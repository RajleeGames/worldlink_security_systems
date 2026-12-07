{% load static %}

const VERSION = "{{ pwa_cache_version|escapejs }}-brand9";
const STATIC_CACHE = (
    `worldlink-static-${VERSION}`
);
const OFFLINE_CACHE = (
    `worldlink-offline-${VERSION}`
);

const OFFLINE_URL = (
    "{% url 'offline-page' %}"
);

const PRECACHE_URLS = [
    OFFLINE_URL,
    "{% static 'seo/icon-192.png' %}",
    "{% static 'seo/icon-512.png' %}",
    "{% static 'seo/apple-touch-icon.png' %}",
];


self.addEventListener(
    "install",
    function (event) {
        event.waitUntil(
            caches
                .open(OFFLINE_CACHE)
                .then(
                    function (cache) {
                        return cache.addAll(
                            PRECACHE_URLS
                        );
                    }
                )
                .then(
                    function () {
                        return self.skipWaiting();
                    }
                )
        );
    }
);


self.addEventListener(
    "activate",
    function (event) {
        event.waitUntil(
            caches
                .keys()
                .then(
                    function (keys) {
                        return Promise.all(
                            keys
                                .filter(
                                    function (key) {
                                        return (
                                            key.startsWith(
                                                "worldlink-"
                                            )
                                            &&
                                            key !== STATIC_CACHE
                                            &&
                                            key !== OFFLINE_CACHE
                                        );
                                    }
                                )
                                .map(
                                    function (key) {
                                        return caches.delete(
                                            key
                                        );
                                    }
                                )
                        );
                    }
                )
                .then(
                    function () {
                        return self.clients.claim();
                    }
                )
        );
    }
);


self.addEventListener(
    "fetch",
    function (event) {
        const request = event.request;

        if (request.method !== "GET") {
            return;
        }

        const url = new URL(
            request.url
        );

        if (
            url.origin
            !== self.location.origin
        ) {
            return;
        }

        if (
            url.pathname.startsWith(
                "/admin/"
            )
            ||
            url.pathname.startsWith(
                "/portal/"
            )
            ||
            url.pathname.startsWith(
                "/media/private/"
            )
        ) {
            return;
        }

        if (
            request.mode === "navigate"
        ) {
            event.respondWith(
                fetch(request).catch(
                    function () {
                        return caches.match(
                            OFFLINE_URL
                        );
                    }
                )
            );

            return;
        }

        if (
            url.pathname.startsWith(
                "/static/"
            )
        ) {
            event.respondWith(
                caches
                    .match(request)
                    .then(
                        function (
                            cachedResponse
                        ) {
                            if (
                                cachedResponse
                            ) {
                                return (
                                    cachedResponse
                                );
                            }

                            return fetch(
                                request
                            ).then(
                                function (
                                    networkResponse
                                ) {
                                    if (
                                        !networkResponse
                                        ||
                                        networkResponse.status
                                        !== 200
                                    ) {
                                        return (
                                            networkResponse
                                        );
                                    }

                                    const responseCopy = (
                                        networkResponse
                                            .clone()
                                    );

                                    caches
                                        .open(
                                            STATIC_CACHE
                                        )
                                        .then(
                                            function (
                                                cache
                                            ) {
                                                cache.put(
                                                    request,
                                                    responseCopy
                                                );
                                            }
                                        );

                                    return (
                                        networkResponse
                                    );
                                }
                            );
                        }
                    )
            );
        }
    }
);
