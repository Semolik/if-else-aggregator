<script setup lang="ts">
import { type EventStatsDay } from "~/client";
interface LegendItem {
    name: string;
    color: string;
}

const props = defineProps<{
    data: EventStatsDay[];
}>();

const categories: Record<string, LegendItem> = {
    views_count: { name: "Просмотры", color: "#3b82f6" },
    registrations_count: { name: "Регистрации", color: "#10b981" },
    interested_count: { name: "Добавления в избранное", color: "#f59e0b" },
    reviews_count: { name: "Оставленные отзывы", color: "#ef4444" },
};

const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("ru-RU", { day: "numeric", month: "short" });
};

const formatNumber = (value: number) => {
    return value.toString();
};
</script>

<template>
    <div class="chart-container">
        <LineChart
            :data="props.data"
            :height="300"
            :categories="categories"
            :y-axis="Object.keys(categories)"
            :y-num-ticks="5"
            :curve-type="CurveType.Basis"
            :legend-position="LegendPosition.Top"
            :x-formatter="(i) => formatDate(props.data[i]?.date)"
            :y-formatter="formatNumber"
            :margin="{ top: 20, right: 20, bottom: 60, left: 40 }"
            :show-x-axis="true"
            :x-axis-label="'Дата'"
        />
    </div>
</template>

<style scoped>
.chart-container {
    position: relative;
    width: 100%;
}

.x-axis-dates {
    display: flex;
    justify-content: space-between;
    padding: 0 40px;
    margin-top: -20px;
    font-size: 12px;
    color: #666;
}

.date-label {
    flex: 1;
    text-align: center;
}
</style>
