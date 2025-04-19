<template>
    <nuxt-page />
</template>
<script setup>
import { routesNames } from "@typed-router";
import { EventService } from "~/client";
const { event_id } = useRoute().params;
const event = await EventService.getEventFullEventsEventIdFullGet(event_id);
useSeoMeta({
    title: event.name,
    description: event.description,
});
const sections = [
    ...inject("sections"),
    {
        label: event.counterparty.last_accepted_request.name,
        to: {
            name: routesNames.lk.organizations.id.index,
            params: { id: event.counterparty.id },
        },
    },
    {
        label: "Мероприятия",
        to: {
            name: routesNames.lk.events,
            query: { counterpartyId: event.counterparty.id },
        },
    },
    {
        label: event.name,
        to: { name: routesNames.lk.eventId.index, params: { event_id } },
    },
];
provide("event", event);
provide("sections", sections);
</script>
