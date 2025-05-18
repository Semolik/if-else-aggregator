<template>
    <div class="event-page">
        <UBreadcrumb :items="sections" class="hidden md:block" />
        <app-button
            :to="{
                name: routesNames.lk.eventId.index,
                params: { event_id },
            }"
            class="md:!hidden"
            active
        >
            Назад к мероприятию
        </app-button>
        <UCard class="!bg-(--ui-bg)">
            <template #header>
                <div class="flex flex-col gap-4">
                    <h2 class="text-xl font-semibold">
                        Статистика по мероприятию "{{ event.name }}"
                    </h2>
                </div>
            </template>
        </UCard>
        <div class="grid grid-cols-2 gap-2 sm:flex">
            <UCard class="w-full">
                <div class="text-sm text-(--ui-text-muted)">Рейтинг</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ event.rating }}
                    </p>
                </div>
            </UCard>
            <UCard class="w-full">
                <div class="text-sm text-(--ui-text-muted)">В избранном</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.interested_count }}
                    </p>
                </div>
            </UCard>

            <UCard class="w-full">
                <div class="text-sm text-(--ui-text-muted)">Просмотров</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.views_count }}
                    </p>
                </div>
            </UCard>
            <UCard class="w-full">
                <div class="text-sm text-(--ui-text-muted)">Отзывов</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.reviews_count }}
                    </p>
                </div>
            </UCard>

            <UCard class="w-full">
                <div class="text-sm text-(--ui-text-muted)">Регистраций</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.registrations_count }}
                    </p>
                </div>
            </UCard>
        </div>
        <UCard class="!bg-(--ui-bg)">
            <events-stats-chart :data="days" />
            <template #footer>
                <div class="flex flex-col gap-2 mb-2">
                    <div class="flex justify-between text-sm text-gray-500">
                        <span>{{ formatDate(dateRange[0]) }}</span>
                        <span>{{ formatDate(dateRange[1]) }}</span>
                    </div>
                    <USlider
                        v-model="dateRange"
                        :min="minTimestamp"
                        :max="maxTimestamp"
                        :step="86400000"
                        @update:modelValue="handleDateRangeChange"
                        :min-steps-between-thumbs="2"
                        color="neutral"
                    />
                </div>
            </template>
        </UCard>
    </div>
</template>

<script setup>
import { routesNames } from "@typed-router";
import { EventService } from "~/client";

const sections = [
    ...inject("sections"),
    {
        label: "Статистика",
    },
];
useSeoMeta({
    title: "Статистика мероприятия",
    description: "Статистика мероприятия",
});

const { event_id } = useRoute().params;
const event = await EventService.getEventFullEventsEventIdFullGet(event_id);

const minDate = new Date(
    await EventService.getEventStatsMinDateEventsEventIdStatsPeriodMinDateGet(
        event_id
    )
);
const maxDate = new Date();

const oneWeekAgo = new Date();
oneWeekAgo.setDate(oneWeekAgo.getDate() - 7);

const actualMinDate = minDate < oneWeekAgo ? minDate : oneWeekAgo;

const minTimestamp = actualMinDate.getTime();
const maxTimestamp = maxDate.getTime();

const dateRange = ref([
    Math.max(minTimestamp, new Date().setDate(new Date().getDate() - 7)),
    maxTimestamp,
]);

const days = ref([]);
const totalStats =
    await EventService.getEventTotalStatsEventsEventIdStatsGet(event_id);

const formatDate = (timestamp) => {
    return new Date(timestamp).toLocaleDateString("ru-RU", {
        day: "numeric",
        month: "short",
    });
};

const handleDateRangeChange = async ([start, end]) => {
    days.value =
        await EventService.getEventStatsByPeriodEventsEventIdStatsPeriodGet(
            event_id,
            new Date(start).toISOString().split("T")[0],
            new Date(end).toISOString().split("T")[0]
        );
};

handleDateRangeChange(dateRange.value);
</script>

<style scoped lang="scss">
.event-page {
    display: flex;
    flex-direction: column;
    gap: 10px;

    width: 100%;
    @include md {
        padding: 10px;
    }

    .head-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        .badge {
            height: 30px;
        }
        .name {
            font-size: 24px;
            font-weight: 600;
            color: $text-color-secondary;
            margin-bottom: 10px;
        }
    }
}
</style>
