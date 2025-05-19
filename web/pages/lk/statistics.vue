<template>
    <div class="grid 2xl:grid-cols-3 gap-2 h-min w-full">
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

            <div class="grid grid-cols-2 lg:grid-cols-3 gap-2 h-min">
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
        <UCard class="w-full flex items-center justify-center">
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
    </div>
</template>
<script setup>
import { StatisticsService } from "~/client";
const totalStats = await StatisticsService.getUsersStatisticsStatisticsGet();
const organizersLabels = [
    { name: "Организации", color: "#3b82f6" }, // Blue
    { name: "Индивидуальные предприниматели", color: "#14b8a6" }, // Teal
];
</script>
