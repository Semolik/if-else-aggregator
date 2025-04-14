<template>
    <EventsForm :counterparty-id="counterpartyId" />
</template>
<script setup>
const { counterpartyId } = useRoute().query;
</script>
