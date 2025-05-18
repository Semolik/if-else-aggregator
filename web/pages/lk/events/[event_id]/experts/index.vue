<template>
    <div class="experts-page">
        <UBreadcrumb :items="sections" class="hidden md:block" />
        <app-button
            :to="{
                name: routesNames.lk.eventId.index,
                params: { event_id },
            }"
            class="md:!hidden"
            active
        >
            Назад к мероприятию
        </app-button>
        <app-button
            active
            :to="{
                name: routesNames.lk.eventId.eventIdExpertsNew,
                params: { event_id },
            }"
        >
            Создать эксперта
        </app-button>
        <div class="results" v-auto-animate>
            <user-card
                v-for="expert in experts"
                :key="expert.id"
                :user="expert"
                class="user-card overflow-hidden"
                :link-builder="
                    (expert) => ({
                        name: routesNames.lk.eventId.eventIdExpertsExpertId,
                        params: { event_id, expert_id: expert.id },
                    })
                "
            />

            <div class="empty-results" v-if="!experts.length">
                <div class="text-center text-md">Пока нет экспертов</div>
            </div>
        </div>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { EventService } from "~/client";
const sections = [
    ...inject("sections"),

    {
        label: "Эксперты",
    },
];
const { event_id } = useRoute().params;
const experts =
    await EventService.getEventExpertsEventsEventIdExpertsGet(event_id);
</script>
<style lang="scss" scoped>
.experts-page {
    display: flex;
    flex-direction: column;
    gap: 10px;
    @include md {
        padding: 10px;
    }
    width: 100%;
    .results {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
        gap: 10px;
        padding-bottom: 20px;

        grid-template-rows: min-content;

        .empty-results {
            grid-column: 1 / -1;
            display: flex;
            justify-content: center;
            align-items: center;
        }
    }
}
</style>
