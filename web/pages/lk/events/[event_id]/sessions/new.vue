<template>
    <events-session-form :event_id="event_id" />
</template>
<script setup>
const { event_id } = useRoute().params;
</script>
