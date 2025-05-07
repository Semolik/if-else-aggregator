<script setup>
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
const codeVerifier = localStorage.getItem("core_verifier");
localStorage.removeItem("core_verifier");

if (codeVerifier) {
    const query = new URLSearchParams(window.location.search);
    fetch("/api/auth/vk/callback", {
        method: "POST",
        credentials: "include",
        headers: {
            "Content-Type": "application/json",
            "X-Requested-With": "XMLHttpRequest",
        },
        body: JSON.stringify({
            code_verifier: codeVerifier,
            ...Object.fromEntries(query.entries()),
        }),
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
<template></template>
