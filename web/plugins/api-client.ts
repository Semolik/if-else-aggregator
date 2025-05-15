import { OpenAPI } from "@/client";
export default defineNuxtPlugin((nuxtApp) => {
    if (import.meta.server) {
        const cookie = useCookie("fastapiusersauth");
        console.log("cookie", cookie.value);
        OpenAPI.HEADERS = {
            Cookie: `fastapiusersauth=${cookie.value}`,
        };
    }
    const runtimeConfig = useRuntimeConfig();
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
