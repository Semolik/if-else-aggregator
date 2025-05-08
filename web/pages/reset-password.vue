<template>
    <change-password :token="token" />
</template>
<script setup>
const {
    query: { token },
} = useRoute();
</script>
