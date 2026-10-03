// ============================================================
// EzGarden PWA Service Worker
// ============================================================
//
// Handles:
//
// - PWA static file caching
// - Offline static resources
// - Cache updates
// - Network-first page loading
//
// IMPORTANT:
//
// API requests and POST requests are NOT cached.
// This ensures ESP32 / pump / irrigation / fertilisation
// commands always communicate with Django.
//
// ============================================================


const CACHE_NAME = "ezgarden-v2";


// ============================================================
// STATIC FILES
// ============================================================

const STATIC_ASSETS = [

    "/static/app/manifest.json",

    "/static/app/img/icon-192.png",

    "/static/app/img/icon-512.png"

];


// ============================================================
// INSTALL
// ============================================================

self.addEventListener(

    "install",

    function (event) {

        console.log(
            "[EzGarden] Service Worker installing..."
        );


        event.waitUntil(

            caches
                .open(CACHE_NAME)

                .then(

                    function (cache) {

                        console.log(
                            "[EzGarden] Caching PWA assets"
                        );

                        return cache.addAll(
                            STATIC_ASSETS
                        );

                    }

                )

        );


        self.skipWaiting();

    }

);


// ============================================================
// ACTIVATE
// ============================================================

self.addEventListener(

    "activate",

    function (event) {

        console.log(
            "[EzGarden] Service Worker activating..."
        );


        event.waitUntil(

            caches
                .keys()

                .then(

                    function (cacheNames) {

                        return Promise.all(

                            cacheNames.map(

                                function (cacheName) {

                                    if (
                                        cacheName !==
                                        CACHE_NAME
                                    ) {

                                        console.log(
                                            "[EzGarden] Removing old cache:",
                                            cacheName
                                        );

                                        return caches.delete(
                                            cacheName
                                        );

                                    }

                                }

                            )

                        );

                    }

                )

        );


        self.clients.claim();

    }

);


// ============================================================
// FETCH
// ============================================================

self.addEventListener(

    "fetch",

    function (event) {

        const request =
            event.request;


        // ====================================================
        // IGNORE NON-GET REQUESTS
        // ====================================================
        //
        // POST requests must NEVER be cached.
        //
        // This is important for:
        //
        // - Irrigation ON/OFF
        // - Fertilisation
        // - Garden settings
        // - Scene settings
        // - Login
        // - Registration
        // - Co-host
        //
        // ====================================================

        if (
            request.method !== "GET"
        ) {

            return;

        }


        const requestURL =
            new URL(
                request.url
            );


        // ====================================================
        // IGNORE API REQUESTS
        // ====================================================
        //
        // Sensor and hardware information should always
        // come directly from Django.
        //
        // Never return old cached sensor/pump information.
        //
        // ====================================================

        if (
            requestURL.pathname.startsWith(
                "/api/"
            )
        ) {

            return;

        }


        // ====================================================
        // HTML / PAGE NAVIGATION
        // ====================================================
        //
        // NETWORK FIRST
        //
        // Always try Django first so the user receives the
        // latest garden information.
        //
        // ====================================================

        if (
            request.mode === "navigate"
        ) {

            event.respondWith(

                fetch(request)

                    .then(

                        function (response) {

                            return response;

                        }

                    )

                    .catch(

                        function () {

                            return caches.match(
                                request
                            );

                        }

                    )

            );


            return;

        }


        // ====================================================
        // STATIC FILES
        // ====================================================
        //
        // CACHE FIRST
        //
        // CSS / icons / JavaScript can be loaded from cache.
        //
        // ====================================================

        if (
            requestURL.pathname.startsWith(
                "/static/"
            )
        ) {

            event.respondWith(

                caches
                    .match(request)

                    .then(

                        function (cachedResponse) {

                            if (
                                cachedResponse
                            ) {

                                return cachedResponse;

                            }


                            return fetch(request)

                                .then(

                                    function (response) {

                                        // Do not cache invalid
                                        // responses.

                                        if (
                                            !response ||
                                            response.status !== 200
                                        ) {

                                            return response;

                                        }


                                        const responseClone =
                                            response.clone();


                                        caches
                                            .open(CACHE_NAME)

                                            .then(

                                                function (cache) {

                                                    cache.put(
                                                        request,
                                                        responseClone
                                                    );

                                                }

                                            );


                                        return response;

                                    }

                                );

                        }

                    )

            );


            return;

        }


        // ====================================================
        // EVERYTHING ELSE
        // ====================================================
        //
        // Network first.
        //
        // ====================================================

        event.respondWith(

            fetch(request)

                .catch(

                    function () {

                        return caches.match(
                            request
                        );

                    }

                )

        );

    }

);