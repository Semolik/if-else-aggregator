import { useAuthStore } from "@/stores/auth";
import { storeToRefs } from "pinia";
import { routesNames } from "@typed-router";
export const useAuthMiddleware = async (context, userType) => {
    const authStore = useAuthStore();
    const { logined } = storeToRefs(authStore);
    await authStore.getUserData();
    if (
        !logined.value ||
        (userType && !authStore.roleEqualOrHigher(userType))
    ) {
        return navigateTo({ name: routesNames.login });
    }
};
