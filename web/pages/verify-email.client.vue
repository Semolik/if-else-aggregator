<script setup>
const {
    query: { token },
} = useRoute();

const { $toast } = useNuxtApp();
const router = useRouter();

const request = await useFetch(`/api/auth/verify`, {
    method: "POST",
    body: { token },
});

if (request?.value?.statusCode !== 204) {
    console.error(request?.value);
    $toast.error("Ошибка при подтверждении почты");
} else {
    $toast.success("Почта успешно подтверждена");
}
router.push("/");
</script>
<template></template>
