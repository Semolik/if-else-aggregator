<template>
    <div class="similar-events">
        <div class="section-title">Похожие события</div>
        <div class="results" v-auto-animate>
            <events-card
                v-for="event in similarEvents"
                :key="event.id"
                :event="event"
                :to="{
                    name: routesNames.eventsEventId,
                    params: { event_id: event.id },
                }"
            />
        </div>
    </div>
</template>
<script setup>
import { EventService } from "~/client";
import { useAppStateStore } from "~/stores/app-state";
import { routesNames } from "@typed-router";
const appStateStore = useAppStateStore();
const { event_id } = defineProps({
    event_id: {
        type: String,
        required: true,
    },
});
const similarEvents = (
    await EventService.getSimilarEventsEventsEventIdSimilarGet(
        event_id,
        appStateStore.city_id
    )
).slice(0, 6);
</script>
<style scoped lang="scss">
.similar-events {
    display: flex;
    width: 100%;
    gap: 10px;
    flex-direction: column;
    margin-inline: 10px;
    .section-title {
        font-size: 20px;
        font-weight: bold;
        margin-right: auto;
        color: #333;
        @include md(true) {
            font-size: 24px;
            line-height: 28px;
        }
    }
    .results {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        @include md(true) {
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
        }
        gap: 10px;
    }
}
</style>
