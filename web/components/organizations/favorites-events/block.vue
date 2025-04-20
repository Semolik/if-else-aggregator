<template>
    <HomePageSection
        name="Мероприятия от избранных организаторов"
        v-if="events.length"
        :to="{
            name: routesNames.eventsFavoritesOrganizers,
        }"
    >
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
    </HomePageSection>
</template>
<script setup>
import { CounterpartiesService } from "@/client";
import { routesNames } from "@typed-router";
const events =
    await CounterpartiesService.getFavoriteCounterpartiesEventsCounterpartiesFavoritesEventsGet(
        "",
        1,
        "all"
    );
</script>
<style scoped lang="scss">
.results {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    width: 100%;
    grid-template-rows: min-content;
    gap: 10px;
}
</style>
