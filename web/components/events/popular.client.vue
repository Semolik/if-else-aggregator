<template>
    <HomePageSection
        :name="
            appStateStore.selectedCity
                ? `Популярные события в ${appStateStore.selectedCity?.name}`
                : 'Популярные события'
        "
        no-link
    >
        <div class="results" v-auto-animate>
            <events-card
                v-for="event in popularEvents"
                :key="event.id"
                :event="event"
                :to="{
                    name: routesNames.eventsEventId,
                    params: { event_id: event.id },
                }"
            />
        </div>
    </HomePageSection>
</template>
<script setup>
import { useAppStateStore } from "~/stores/app-state";
import { EventService } from "~/client";
import { routesNames } from "@typed-router";
const appStateStore = useAppStateStore();
const popularEvents = ref([]);
watch(
    () => appStateStore.city_id_,
    async () => {
        popularEvents.value = (
            await EventService.getPopularEventsByCityEventsPopularGet(
                appStateStore.city_id,
                null,
                1
            )
        ).slice(0, 8);
    },
    { immediate: true }
);
</script>
<style lang="scss" scoped>
.results {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    width: 100%;
    grid-template-rows: min-content;
    gap: 10px;
}
</style>
