<script setup>
import { AuthService } from "~/client";
const {
    query: { token },
} = useRoute();

const { $toast } = useNuxtApp();
const router = useRouter();

try {
    await AuthService.verifyVerifyAuthVerifyPost({ token });
    $toast.success("Почта успешно подтверждена");
} catch (error) {
    console.error(error);
    $toast.error("Ошибка при подтверждении почты");
}

router.push("/");
</script>
<template></template>
