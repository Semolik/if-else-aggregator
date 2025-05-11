<template>
    <div class="event-sessions-page">
        <div class="event-sessions-page-content">
            <div class="flex gap-2">
                <app-button
                    active
                    :to="{
                        name: routesNames.lk.eventId.index,
                        params: { event_id },
                    }"
                    class="aspect-[1/1] flex items-center justify-center"
                >
                    <Icon name="material-symbols:arrow-back" />
                </app-button>
                <app-button
                    active
                    :to="{
                        name: routesNames.lk.eventId.eventIdSessionsNew,
                        params: { event_id },
                    }"
                    class="w-full"
                >
                    Создать сессию
                </app-button>
            </div>
            <div id="mobile-filters" class="mobile-filters"></div>
            <div class="days" v-auto-animate>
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
            <div
                v-if="!sessions.length"
                class="flex justify-center items-center flex-grow"
            >
                Ничего не найдено
            </div>
        </div>

        <div class="filters-wrapper">
            <ClientOnly>
                <teleport
                    v-if="mounted"
                    to="#mobile-filters"
                    :disabled="$viewport.isGreaterThan('xl')"
                >
                    <div class="filters">
                        <div
                            :class="[
                                'filters__item',
                                { active: selectedFilter === filter.value },
                            ]"
                            v-for="filter in filters"
                            :key="filter.value"
                            @click="selectedFilter = filter.value"
                        >
                            {{ filter.name }}
                        </div>
                    </div>
                </teleport>
            </ClientOnly>
        </div>
    </div>
</template>

<script setup>
import { routesNames } from "@typed-router";
import { EventService } from "~/client";
const { event_id } = useRoute().params;

const filters = ref([
    { name: "Все", value: "all" },
    { name: "Проходят сейчас и предстоящие", value: "upcoming" },
]);
const selectedFilter = ref(filters.value[1].value);
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});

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
const sessions = ref(
    await EventService.getEventSessionsEventsEventIdSessionsGet(
        event_id,
        selectedFilter.value === "upcoming"
    )
);

watch(
    () => selectedFilter.value,
    async (newValue) => {
        sessions.value =
            await EventService.getEventSessionsEventsEventIdSessionsGet(
                event_id,
                selectedFilter.value === "upcoming"
            );
    }
);
if (!sessions.value.length) {
    selectedFilter.value = "all";
}

const sessionsByDay = computed(() => {
    const grouped = {};
    sessions.value.forEach((session) => {
        const day = new Date(session.start_date).toLocaleDateString();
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
    display: grid;
    grid-template-columns: 1fr 300px;
    padding: 10px;
    gap: 20px;
    width: 100%;
    @include xxl(true) {
        grid-template-columns: 1fr;
        grid-template-rows: 1fr;
        padding: 0;
    }
    .event-sessions-page-content {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
    }
    .mobile-filters {
        &:empty {
            display: none;
        }
        display: flex;
        .filters {
            position: relative;
            flex-direction: row;
            flex-wrap: wrap;
            width: 100%;

            .filters__item {
                flex-grow: 1;
                padding: 8px 20px;
                text-align: center;
            }
        }
    }
    .filters {
        position: fixed;
        padding: 10px;
        border: 1px solid $border-color;
        border-radius: 10px;
        min-width: 300px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        height: min-content;
        .filters__item {
            padding: 10px;
            border-radius: 10px;
            cursor: pointer;
            user-select: none;

            &.active {
                background-color: black;
                color: white;
            }

            &:not(.active):hover {
                background-color: rgba(0, 0, 0, 0.05);
            }
        }
    }
    .filters-wrapper {
        position: relative;
    }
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
