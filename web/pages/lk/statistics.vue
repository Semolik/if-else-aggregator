<template>
    <div class="grid md:grid-cols-2 2xl:grid-cols-3 gap-2 h-min w-full">
        <div class="flex flex-col gap-2 2xl:col-span-2">
            <UCard class="!bg-(--ui-bg)">
                <template #header>
                    <div class="flex flex-col gap-4">
                        <h2 class="text-xl font-semibold">
                            Статистика по порталу IF-ELSE-AGGREGATOR
                        </h2>
                    </div>
                </template>
            </UCard>

            <div class="grid grid-cols-2 2xl:grid-cols-3 gap-2 h-min">
                <UCard class="w-full">
                    <div class="text-md text-(--ui-text-muted)">
                        Количество администраторов
                    </div>
                    <div class="mt-3 flex items-center justify-between">
                        <p class="text-2xl font-medium">
                            {{ totalStats.total_admins }}
                        </p>
                    </div>
                </UCard>
                <UCard class="w-full">
                    <div class="text-md text-(--ui-text-muted)">
                        Количество модераторов
                    </div>
                    <div class="mt-3 flex items-center justify-between">
                        <p class="text-2xl font-medium">
                            {{ totalStats.total_moderators }}
                        </p>
                    </div>
                </UCard>
                <UCard class="w-full">
                    <div class="text-md text-(--ui-text-muted)">
                        Количество организаторов
                    </div>
                    <div class="mt-3 flex items-center justify-between">
                        <p class="text-2xl font-medium">
                            {{
                                totalStats.total_legal_entities +
                                totalStats.total_individual_entrepreneurs
                            }}
                        </p>
                    </div>
                </UCard>
                <UCard
                    class="w-full col-start-1 col-end-[-1] row-start-3 sm:col-auto sm:row-auto"
                >
                    <div class="text-md text-(--ui-text-muted)">
                        Количество зарегистрированных пользователей
                    </div>
                    <div class="mt-3 flex items-center justify-between">
                        <p class="text-2xl font-medium">
                            {{
                                totalStats.users_from_email +
                                totalStats.users_from_social
                            }}
                        </p>
                    </div>
                    <div class="flex gap-1 flex-wrap mt-2">
                        <UBadge variant="outline" color="secondary">
                            {{ totalStats.users_from_email }}
                            (через email) </UBadge
                        ><UBadge color="neutral" variant="outline">
                            {{ totalStats.users_from_social }}
                            (через соцсети)
                        </UBadge>
                    </div>
                </UCard>

                <UCard class="w-full">
                    <div class="text-md text-(--ui-text-muted)">
                        Количество сфер
                    </div>
                    <div class="mt-3 flex items-center justify-between">
                        <p class="text-2xl font-medium">
                            {{ totalStats.total_spheres }}
                        </p>
                    </div>
                </UCard>
                <UCard class="w-full col-span-2 sm:col-span-1">
                    <div class="text-md text-(--ui-text-muted)">
                        Количество категорий
                    </div>
                    <div class="mt-3 flex items-center justify-between">
                        <p class="text-2xl font-medium">
                            {{ totalStats.total_categories }}
                        </p>
                    </div>
                </UCard>
            </div>
        </div>
        <UCard
            class="w-full flex items-center justify-center lg:col-span-1 relative"
        >
            <DonutChart
                :data="[
                    totalStats.total_legal_entities,
                    totalStats.total_individual_entrepreneurs,
                ]"
                :height="275"
                :radius="0"
                :type="'full'"
                :labels="organizersLabels"
            >
                <div class="absolute text-center">
                    <div class="font-semibold">Организаторы</div>
                    <div class="text-(--ui-text-muted)">
                        {{
                            totalStats.total_legal_entities +
                            totalStats.total_individual_entrepreneurs
                        }}
                    </div>
                </div>
            </DonutChart>
        </UCard>
        <div
            class="flex flex-col gap-2 md:col-span-2 2xl:col-span-3 lg:grid gap-2 grid-cols-2"
        >
            <UCard class="!bg-(--ui-bg)">
                <template #header>
                    <div class="flex flex-col gap-4">
                        <h2 class="text-xl font-semibold">
                            Статистика по организаторам и мероприятиям
                        </h2>
                    </div>
                </template>
                <organizations-stats-chart :data="days" admin />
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
                            @update:modelValue="debouncedHandleDateRangeChange"
                            :min-steps-between-thumbs="2"
                            color="neutral"
                        />
                    </div>
                </template>
            </UCard>
            <UCard class="!bg-(--ui-bg)">
                <template #header>
                    <div class="flex flex-col gap-4">
                        <h2 class="text-xl font-semibold">
                            Регистрации на мероприятия
                        </h2>
                    </div>
                </template>
                <registration-stats-chart :data="registrationDays" />
                <template #footer>
                    <div class="flex flex-col gap-2 mb-2">
                        <div class="flex justify-between text-sm text-gray-500">
                            <span>{{
                                formatDate(registrationsDateRange[0])
                            }}</span>
                            <span>{{
                                formatDate(registrationsDateRange[1])
                            }}</span>
                        </div>
                        <USlider
                            v-model="registrationsDateRange"
                            :min="registrationsMinTimestamp"
                            :max="registrationsMaxTimestamp"
                            :step="86400000"
                            @update:modelValue="
                                debouncedRegistrationsHandleDateRangeChange
                            "
                            :min-steps-between-thumbs="2"
                            color="neutral"
                        />
                    </div>
                </template>
            </UCard>
            <UCard class="!bg-(--ui-bg)">
                <template #header>
                    <div class="flex flex-col gap-4">
                        <h2 class="text-xl font-semibold">
                            Регистрации и блокировки
                        </h2>
                    </div>
                </template>
                <auth-stats-chart :data="authStatsDays" />
                <template #footer>
                    <div class="flex flex-col gap-2 mb-2">
                        <div class="flex justify-between text-sm text-gray-500">
                            <span>{{ formatDate(authStatsDateRange[0]) }}</span>
                            <span>{{ formatDate(authStatsDateRange[1]) }}</span>
                        </div>
                        <USlider
                            v-model="authStatsDateRange"
                            :min="authStatsMinTimestamp"
                            :max="authStatsMaxTimestamp"
                            :step="86400000"
                            @update:modelValue="
                                debouncedAuthStatsHandleDateRangeChange
                            "
                            :min-steps-between-thumbs="2"
                            color="neutral"
                        />
                    </div>
                </template>
            </UCard>
            <UCard class="!bg-(--ui-bg)">
                <template #header>
                    <div class="flex flex-col gap-4">
                        <h2 class="text-xl font-semibold">
                            Статистика по городам
                        </h2>
                    </div>
                </template>
                <UTable
                    style="max-width: 80vw"
                    :data="citiesStats"
                    :columns="[
                        { accessorKey: 'city_name', header: 'Город' },
                        {
                            accessorKey: 'online_events_count',
                            header: 'Онлайн-мероприятия',
                        },
                        {
                            accessorKey: 'offline_events_count',
                            header: 'Оффлайн-мероприятия',
                        },
                        {
                            accessorKey: 'total_events_count',
                            header: 'Всего мероприятий',
                        },
                    ]"
            /></UCard>
        </div>
    </div>
</template>

<script setup>
import { StatisticsService } from "~/client";
useSeoMeta({
    title: "Статистика",
});

const totalStats = await StatisticsService.getUsersStatisticsStatisticsGet();
const organizersLabels = [
    { name: "Организации", color: "#3b82f6" },
    { name: "Индивидуальные предприниматели", color: "#14b8a6" },
];

const formatDate = (timestamp) => {
    return new Date(timestamp).toLocaleDateString("ru-RU", {
        day: "numeric",
        month: "short",
    });
};

const periodMin = new Date(
    await StatisticsService.getMinDateStatisticsPeriodMinDateGet()
);
const maxDate = new Date();
const minTimestamp = periodMin.getTime();
const maxTimestamp = maxDate.getTime();
const dateRange = ref([minTimestamp, maxTimestamp]);
const days = ref([]);

const fetchOrganizationStats = async ([start, end]) => {
    days.value =
        await StatisticsService.getCounterpartyStatisticsStatisticsPeriodGet(
            new Date(start).toISOString().split("T")[0],
            new Date(end).toISOString().split("T")[0]
        );
};

const debouncedHandleDateRangeChange = useDebounceFn(
    fetchOrganizationStats,
    500
);

const registrationsMinDate = new Date(
    await StatisticsService.getRegistrationsMinDateStatisticsRegistrationsPeriodMinDateGet()
);
const registrationsMinTimestamp = registrationsMinDate.getTime();
const registrationsMaxTimestamp = maxDate.getTime();
const registrationsDateRange = ref([
    registrationsMinTimestamp,
    registrationsMaxTimestamp,
]);
const registrationDays = ref([]);

const fetchRegistrationStats = async ([start, end]) => {
    registrationDays.value =
        await StatisticsService.getRegistrationsStatisticsStatisticsRegistrationsPeriodGet(
            new Date(start).toISOString().split("T")[0],
            new Date(end).toISOString().split("T")[0]
        );
};

const debouncedRegistrationsHandleDateRangeChange = useDebounceFn(
    fetchRegistrationStats,
    500
);
const authStatsMinDate = new Date(
    await StatisticsService.getAuthMinDateStatisticsAuthPeriodMinDateGet()
);
const authStatsMinTimestamp = authStatsMinDate.getTime();
const authStatsMaxTimestamp = maxDate.getTime();
const authStatsDateRange = ref([authStatsMinTimestamp, authStatsMaxTimestamp]);
const authStatsDays = ref([]);
const fetchAuthStats = async ([start, end]) => {
    authStatsDays.value =
        await StatisticsService.getUsersStatisticsStatisticsAuthPeriodGet(
            new Date(start).toISOString().split("T")[0],
            new Date(end).toISOString().split("T")[0]
        );
};
const citiesStats =
    await StatisticsService.getCitiesStatisticsStatisticsCitiesGet();

const debouncedAuthStatsHandleDateRangeChange = useDebounceFn(
    fetchAuthStats,
    500
);
onMounted(async () => {
    await Promise.all([
        fetchOrganizationStats(dateRange.value),
        fetchRegistrationStats(registrationsDateRange.value),
        fetchAuthStats(authStatsDateRange.value),
    ]);
});
</script>
