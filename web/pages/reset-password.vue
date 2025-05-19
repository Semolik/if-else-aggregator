<template>
    <change-password :token="token" />
</template>
<script setup>
useSeoMeta({
    title: "Сброс пароля",
    meta: [
        {
            name: "description",
            content: "Сброс пароля",
        },
    ],
});
const {
    query: { token },
} = useRoute();
</script>
