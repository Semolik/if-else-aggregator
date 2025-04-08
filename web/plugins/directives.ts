import { useAuthStore } from "~/stores/auth";
import { useAppStateStore } from "~/stores/app-state";

export default defineNuxtPlugin((nuxtApp) => {
    nuxtApp.vueApp.directive("click-logined", {
        mounted(el, binding) {
            const authStore = useAuthStore();
            const appStateStore = useAppStateStore();
            const clickHandler = () => {
                if (typeof binding.value === "function") {
                    if (authStore.logined) {
                        binding.value();
                    } else {
                        appStateStore.openLoginModal();
                    }
                }
            };

            el.addEventListener("click", clickHandler);
        },
        unmounted(el) {
            if (el.__clickHandler) {
                el.removeEventListener("click", el.__clickHandler);
            }
        },
    });
});
