<template>
    <div class="event-sessions-page">
        <UBreadcrumb :items="sections" />
        <app-button
            active
            :to="{
                name: routesNames.lk.eventId.eventIdSessionsNew,
                params: { event_id },
            }"
        >
            Создать сессию
        </app-button>
        <div class="days">
            <div
                class="day"
                v-for="(sessions, day) in sessionsByDay"
                :key="day"
            >
                <div class="day-header">
                    {{ day }}
                </div>
                <list
                    :link-builder="
                        (session) => ({
                            name: routesNames.lk.sessionsEventSessionId,
                            params: { event_session_id: session.id },
                        })
                    "
                    :items="sessions"
                >
                    <template #item="{ item }">
                        <div class="w-full text-center">
                            Сессия {{ getTimeRange(item) }}
                        </div>
                    </template>
                </list>
            </div>
        </div>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { EventService } from "~/client";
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
const getTimeRange = (session) => {
    const start = new Date(session.start_date);
    const end = new Date(session.end_date);
    return `${start.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
    })} - ${end.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
    })}`;
};
const sessions = (
    await EventService.getEventSessionsEventsEventIdSessionsGet(event_id)
).map((session) => ({
    ...session,
    start_date: new Date(session.start_date),
    end_date: new Date(session.end_date),
}));

const sessionsByDay = computed(() => {
    const grouped = {};
    sessions.forEach((session) => {
        const day = session.start_date.toLocaleDateString();
        if (!grouped[day]) {
            grouped[day] = [];
        }
        grouped[day].push(session);
    });
    return grouped;
});
</script>
<style scoped lang="scss">
.event-sessions-page {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 10px;
    width: 100%;
    height: 100%;

    .days {
        display: flex;
        flex-direction: column;
        gap: 10px;
        margin-top: 10px;

        .day {
            display: flex;
            flex-direction: column;
            gap: 10px;

            .day-header {
                font-size: 18px;
                font-weight: bold;
                color: $text-color;
            }
        }
    }
}
</style>
