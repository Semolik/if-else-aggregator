<script setup lang="ts">
import { type CounterpartyStatsDay } from "~/client";

interface LegendItem {
    name: string;
    color: string;
}

const props = defineProps<{
    data: CounterpartyStatsDay[];
    admin?: boolean;
}>();

const categories: Record<string, LegendItem> = {
    events_views_count: { name: "Просмотры мероприятий", color: "#3b82f6" },
    events_favorites_count: {
        name: "Добавления мероприятий в избранное",
        color: "#10b981",
    },

    counterparty_favorites_count: {
        name: "Добавления организации в избранное",
        color: "#8b5cf6",
    },
    notifications_subscriptions_count: {
        name: "Подписки на уведомления",
        color: "#f97316",
    },
    counterparty_views_count: {
        name: "Просмотры организации",
        color: "#ec4899",
    },
    reviews_count: { name: "Оставленные отзывы", color: "#ef4444" },
};
if (props.admin) {
    delete categories.notifications_subscriptions_count;
}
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
            :height="admin ? 200 : 300"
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
