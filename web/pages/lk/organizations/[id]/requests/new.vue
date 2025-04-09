<template>
    <organizations-request-page :counterparty-id="id" />
</template>
<script setup>
const { id } = useRoute().params;
</script>
