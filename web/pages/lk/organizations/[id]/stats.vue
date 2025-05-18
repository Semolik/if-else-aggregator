<template>
    <div class="event-page">
        <UBreadcrumb :items="sections" class="hidden md:block" />
        <app-button
            :to="{
                name: routesNames.lk.organizations.id.index,
                params: { id },
            }"
            class="md:!hidden"
            active
        >
            Назад к организации
        </app-button>
        <UCard class="!bg-(--ui-bg)">
            <template #header>
                <div class="flex flex-col gap-4">
                    <h2 class="text-xl font-semibold">
                        Статистика по организации "{{
                            counterparty.last_accepted_request.name
                        }}"
                    </h2>
                </div>
            </template>
        </UCard>
        <div class="grid grid-cols-2 gap-2 md:grid-cols-3 lg:flex">
            <UCard class="w-full">
                <div class="text-md text-(--ui-text-muted)">Рейтинг</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.rating }}
                    </p>
                </div>
            </UCard>
            <UCard class="w-full">
                <div class="text-md text-(--ui-text-muted)">
                    Подписаны на уведомления
                </div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.notifications_subscriptions_count }}
                    </p>
                </div>
            </UCard>

            <UCard class="w-full">
                <div class="text-md text-(--ui-text-muted)">В избранном</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.favorites_count }}
                    </p>
                </div>
            </UCard>
            <UCard class="w-full">
                <div class="text-sm text-(--ui-text-muted)">
                    Отзывов на мероприятиях
                </div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.reviews_count }}
                    </p>
                </div>
            </UCard>
            <UCard class="w-full">
                <div class="text-md text-(--ui-text-muted)">Мероприятий</div>
                <div class="mt-3 flex items-center justify-between">
                    <p class="text-2xl font-medium">
                        {{ totalStats.events_count }}
                    </p>
                </div>
            </UCard>
        </div>
        <UCard class="!bg-(--ui-bg)">
            <organizations-stats-chart :data="days" />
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
import { CounterpartiesService } from "~/client";
const { id } = useRoute().params;
const counterparty = inject("counterparty");
const totalStats =
    await CounterpartiesService.getCounterpartyStatsCounterpartiesIdStatsGet(
        id
    );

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
const minDate = new Date(
    await CounterpartiesService.getCounterpartyMinDateCounterpartiesIdStatsPeriodMinDateGet(
        id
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

const formatDate = (timestamp) => {
    return new Date(timestamp).toLocaleDateString("ru-RU", {
        day: "numeric",
        month: "short",
    });
};

const handleDateRangeChange = async ([start, end]) => {
    days.value =
        await CounterpartiesService.getCounterpartyStatsPeriodCounterpartiesIdStatsPeriodGet(
            id,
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
