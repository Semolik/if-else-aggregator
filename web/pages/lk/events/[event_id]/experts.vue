<template>
    <div class="experts-page">
        <UBreadcrumb :items="sections" />
        <app-button active> Создать организатора </app-button>
        <div class="results" v-auto-animate>
            <user-card
                v-for="expert in experts"
                :key="expert.id"
                :user="expert"
                class="user-card overflow-hidden"
                :link-builder="
                    (expert) => ({
                        name: routesNames.user,
                        params: { user_id: expert.id },
                    })
                "
                :no-link="false"
            />

            <div class="empty-results" v-if="!experts.length">
                <div class="text-center text-md">Пока нет экспертов</div>
            </div>
        </div>
    </div>
</template>
<script setup>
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
    padding: 10px;
    width: 100%;
    .results {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
        gap: 10px;
        padding-bottom: 20px;
        height: 100%;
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
