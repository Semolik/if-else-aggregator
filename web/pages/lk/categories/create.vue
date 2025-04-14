<template>
    <CategoriesEditPage :parent-id="parent_id || null" />
</template>
<script setup>
const { parent_id } = useRoute().query;
</script>
