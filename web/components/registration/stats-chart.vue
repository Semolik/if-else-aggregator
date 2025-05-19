<script setup lang="ts">
interface StatsDay {
    date: string;
    registrations_count: number;
    accepted_registrations_count: number;
    rejected_registrations_count: number;
}

interface LegendItem {
    name: string;
    color: string;
}

const props = defineProps<{
    data: StatsDay[];
    admin?: boolean;
}>();

const categories: Record<string, LegendItem> = {
    registrations_count: { name: "Регистраций", color: "#3b82f6" },
    accepted_registrations_count: {
        name: "Принятых регистраций",
        color: "#10b981",
    },
    rejected_registrations_count: {
        name: "Отклоненных регистраций",
        color: "#ef4444",
    },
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
            :height="225"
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
</style>
