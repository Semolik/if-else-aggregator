<template>
    <div class="flex flex-col gap-4 w-full">
        <UCard class="!bg-(--ui-bg)">
            <template #header>
                <div class="flex flex-col gap-4">
                    <h2 class="text-xl font-semibold">
                        Статистика по порталу IF-ELSE-AGGREGATOR
                    </h2>
                </div>
            </template>
        </UCard>
        <div class="grid grid-cols-2 gap-2 md:grid-cols-3 lg:flex">
            <div class="flex gap-2 w-full h-min">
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
            </div>
            <UCard class="w-full">
                <DonutChart
                    :data="DonutData"
                    :height="275"
                    :radius="0"
                    :type="'full'"
                    :labels="marketShareLabels"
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
    </div>
</template>
<script setup>
import { StatisticsService } from "~/client";
const totalStats = await StatisticsService.getUsersStatisticsStatisticsGet();
const DonutData = [
    totalStats.total_legal_entities,
    totalStats.total_individual_entrepreneurs,
];
const marketShareLabels = [
    { name: "Организации", color: "#3b82f6" }, // Blue
    { name: "Индивидуальные предприниматели", color: "#14b8a6" }, // Teal
];
</script>
