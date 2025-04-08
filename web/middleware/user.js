import { UserRole } from "@/client";
import { useAuthStore } from "@/stores/auth";
import { storeToRefs } from "pinia";
import { routesNames } from "@typed-router";
export default defineNuxtRouteMiddleware(async (context) => {
    const authStore = useAuthStore();
    const { logined } = storeToRefs(authStore);
    await authStore.getUserData();
    if (!logined.value || !authStore.roleEqualOrHigher(UserRole.USER)) {
        return navigateTo({ name: routesNames.login });
    }
});
