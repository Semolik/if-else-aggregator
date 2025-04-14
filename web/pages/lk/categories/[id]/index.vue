<template>
    <categories-page :parent-id="id" />
</template>
<script setup>
const { id } = useRoute().params;
</script>
