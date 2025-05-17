<template>
    <div class="page" ref="scrollContainer">
        <UBreadcrumb :items="sections" />
        <div class="block">
            <div class="name">Рекомендации</div>

            <div class="events" v-auto-animate>
                <div v-if="events.length === 0" class="no-events">
                    Нет мероприятий
                </div>
                <div class="results" v-auto-animate>
                    <events-card
                        v-for="event in events"
                        :key="event.id"
                        :event="event"
                        :to="{
                            name: routesNames.eventsEventId,
                            params: { event_id: event.id },
                        }"
                    />
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { EventService } from "@/client";
import { routesNames } from "@typed-router";
import { useAppStateStore } from "~/stores/app-state";
const events = ref([]);
const hasMore = ref(true);
const isLoading = ref(false);
const page = ref(1);
useSeoMeta({
    title: `Рекомендации`,
});

const sections = computed(() => [
    { label: "Главная", to: { name: routesNames.index } },
    { label: "Рекомендации", to: { name: routesNames.eventsRecommendations } },
]);
const appStateStore = useAppStateStore();
const scrollContainer = ref(null);
const loadMore = async (replace) => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data = await EventService.getPopularEventsEventsRecommendedGet(
            appStateStore.city_id,
            page.value
        );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                events.value = [];
            }
            hasMore.value = false;
            return;
        }
        if (replace) {
            events.value = data;
        } else {
            events.value = [...events.value, ...data];
        }
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};
let resetScroll = false;
const resetedState = ref(false);
onMounted(() => {
    resetScroll = useInfiniteScroll(
        scrollContainer,
        (e) => {
            if (resetedState.value) {
                resetedState.value = false;
                loadMore(true);
            } else {
                loadMore(false);
            }
        },
        {
            distance: 100,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    ).reset;
});
</script>
<style scoped lang="scss">
.page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    width: 100%;

    .block {
        display: flex;
        flex-direction: column;
        gap: 10px;

        width: 100%;

        .name {
            font-size: 24px;
            font-weight: 600;
            margin-bottom: 10px;
            color: $text-color;
        }

        .events {
            .results {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
                gap: 10px;
                overflow: hidden;
                &:not(:has(:empty)) {
                    grid-template-rows: min-content;
                }
                .events-card {
                    border: 1px solid #ddd;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
                    transition: transform 0.3s ease;

                    &:hover {
                        transform: translateY(-5px);
                    }
                }
            }
        }
    }
}
</style>
