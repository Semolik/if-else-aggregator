<template>
    <organizations-request-page :request-edit-id="id" />
</template>
<script setup>
const { id } = useRoute().params;
</script>
