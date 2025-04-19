<template>
    <tags-page for-moderator />
</template>
<script setup>
definePageMeta({
    middleware: ["moderator"],
    layout: "lk",
});
</script>
