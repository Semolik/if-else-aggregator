<template>
    <expert-form :expert_id="expert_id" />
</template>
<script setup>
const { expert_id } = useRoute().params;
</script>
