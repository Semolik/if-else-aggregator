<template>
    <EventsForm :eventId="event_id" />
</template>
<script setup>
const { event_id } = useRoute().params;
</script>
