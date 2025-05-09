<template>
    <div class="event-sessions-page">
        <UBreadcrumb :items="sections" />
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
const { event_id } = useRoute().params;
const sections = [
    ...inject("sections"),
    {
        label: "Сессии",
        to: {
            name: routesNames.lk.eventId.eventIdSessions,
            params: { event_id },
        },
    },
];
</script>
<style scoped lang="scss">
.event-sessions-page {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 10px;
    width: 100%;
}
</style>
