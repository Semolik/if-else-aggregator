<script setup>
const {
    query: { token },
} = useRoute();

const { $toast } = useNuxtApp();
const router = useRouter();

const { error, request } = await useFetch(`/api/auth/verify`, {
    method: "POST",
    body: { token },
});
if (error?.value || request?.value?.status !== 200) {
    let req = error?.value || request;
    if (req) {
        $toast.error(HandleAxiosError(req).message);
    } else {
        $toast.error("Ошибка при подтверждении почты");
    }
} else {
    $toast.success("Почта успешно подтверждена");
}
router.push("/");
</script>
<template></template>
