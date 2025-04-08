// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
    compatibilityDate: "2024-11-01",
    devtools: { enabled: true },

    modules: [
        "@pinia/nuxt",
        "@nuxtjs/google-fonts",
        "@nuxt/icon",
        "@formkit/auto-animate/nuxt",
        "@nuxtjs/leaflet",
        "@vueuse/nuxt",
        "@nuxt/ui",
        "nuxt-typed-router",
    ],
    ui: {
        colorMode: false,
    },
    icon: {
        provider: "server",
        localApiEndpoint: "/icons-api",
        serverBundle: {
            collections: ["material-symbols"], // <!--- this
        },
    },
    googleFonts: {
        families: {
            Inter: [400, 600, 700, 800],
        },
        download: true,
    },
    vite: {
        css: {
            preprocessorOptions: {
                scss: {
                    additionalData: [
                        '@use "@/styles/_colors.scss" as *;',
                        '@use "@/styles/helpers.scss" as *;',
                        '@use "@/styles/breakpoints.scss" as *;',
                    ].join(""),
                },
            },
        },
    },
    css: ["@/styles/global.scss", "@/styles/main.css"],
    nitro: {
        devProxy: {
            "/api": {
                target: "http://localhost:8000",
                changeOrigin: true,
                prependPath: true,
                cookieDomainRewrite: false,
            },
        },
    },
});
