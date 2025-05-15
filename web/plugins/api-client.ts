import { OpenAPI } from "@/client";
export default defineNuxtPlugin((nuxtApp) => {
    const runtimeConfig = useRuntimeConfig();
    if (import.meta.server) {
        let cookieParams = {};
        if (process.env.NODE_ENV !== "development") {
            cookieParams = {
                domain: runtimeConfig.public.apiBaseUrl,
                sameSite: "lax",
            };
        }
        const cookie = useCookie("fastapiusersauth", cookieParams);
        console.log("cookie", cookie.value);
        OpenAPI.HEADERS = {
            Cookie: `fastapiusersauth=${cookie.value}`,
        };
    }

    if (process.env.NODE_ENV === "development") {
        OpenAPI.BASE = "http://localhost:8000";
    } else {
        if (import.meta.server) {
            OpenAPI.BASE = "http://api:8000";
        } else {
            OpenAPI.BASE = `https://${runtimeConfig.public.apiBaseUrl}`;
        }
    }

    OpenAPI.WITH_CREDENTIALS = true;
});
