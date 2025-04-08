import { OpenAPI } from "@/client";
export default defineNuxtPlugin((nuxtApp) => {
    if (import.meta.server) {
        const cookie = useCookie("fastapiusersauth");
        OpenAPI.HEADERS = {
            Cookie: `fastapiusersauth=${cookie.value}`,
        };
    }

    OpenAPI.BASE =
        process.env.NODE_ENV === "development"
            ? "http://localhost:8000"
            : import.meta.server
              ? "http://api:8000"
              : "";

    OpenAPI.WITH_CREDENTIALS = true;
});
