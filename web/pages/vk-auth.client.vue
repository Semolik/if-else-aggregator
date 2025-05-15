<script setup>
import { useAuthStore } from "~/stores/auth";
import { AuthService } from "~/client";
const authStore = useAuthStore();
const codeVerifier = localStorage.getItem("core_verifier");
localStorage.removeItem("core_verifier");

if (codeVerifier) {
    const query = new URLSearchParams(window.location.search);
    await AuthService.vkCallbackAuthVkCallbackPost({
        code_verifier: codeVerifier,
        ...Object.fromEntries(query.entries()),
    })
        .then(async (response) => {
            await authStore.getUserData();
        })
        .finally(() => {
            const router = useRouter();
            router.push("/");
        });
}
</script>
