<template>
    <div class="event-page-users">
        <UBreadcrumb :items="sections" />
        <div class="head-line">
            <div class="name">Участники мероприятия {{ event.name }}</div>
        </div>
        <div class="users">
            <div class="user" v-for="user in EventUsers" :key="user.id">
                <div class="user-name">{{ user.name }}</div>
            </div>
            <div class="empty" v-if="EventUsers.length === 0">
                У вашего мероприятия пока нет участников
            </div>
        </div>
    </div>
</template>
<script setup>
import { EventService } from "~/client";
import { routesNames } from "@typed-router";

const { event_id } = useRoute().params;
const sections = [
    ...inject("sections"),
    {
        label: "Участники мероприятия",
        to: { name: routesNames.lk.eventId.eventIdUsers, params: { event_id } },
    },
];

const event = await EventService.getEventFullEventsEventIdFullGet(event_id);
const EventUsers = ref([]);
</script>
<style lang="scss" scoped>
.event-page-users {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 10px;
    width: 100%;
    .head-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        .name {
            font-size: 24px;
            font-weight: 600;
            color: $text-color-secondary;
            margin-bottom: 10px;
        }
    }
}
</style>
