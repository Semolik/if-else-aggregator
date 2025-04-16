<template>
    <EventsForm :eventId="event_id" />
</template>
<script setup>
import { routesNames } from "@typed-router";
const { event_id } = useRoute().params;
</script>
