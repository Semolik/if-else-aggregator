<template>
    <CategoriesEditPage :category-id="id" />
</template>
<script setup>
const { id } = useRoute().params;
</script>
