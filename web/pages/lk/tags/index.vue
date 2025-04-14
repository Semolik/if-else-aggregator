<template>
    <div class="tags-page">
        <div :class="['tags-page-results', { empty: !allResults.length }]">
            <app-button
                active
                class="action"
                :to="{ name: routesNames.lk.tagsCreate }"
            >
                Создать новый тег
            </app-button>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск по тегам"
                type="text"
                height="50px"
            />
            <div class="results" v-auto-animate>
                <nuxt-link
                    v-for="tag in allResults"
                    :key="tag.id"
                    :to="{
                        name: routesNames.lk.tagsIdEdit,
                        params: { id: tag.id },
                    }"
                    class="tag-card"
                >
                    <div class="name">
                        {{ tag.name }}
                    </div>
                    <div class="events-count">
                        {{ tag.events_count }} мероприятий
                    </div>
                </nuxt-link>

                <div v-if="!allResults.length" class="empty-results">
                    <div class="text-lg text-gray-500">Ничего не найдено</div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { TagsService } from "@/client";
import { routesNames } from "@typed-router";
const searchQuery = ref("");
const allResults = ref([]);

watch(
    searchQuery,
    async (value) => {
        allResults.value = await TagsService.getTagsTagsGet(searchQuery.value);
    },
    {
        immediate: true,
    }
);
</script>
<style lang="scss" scoped>
.tags-page {
    padding: 10px;
    gap: 20px;
    width: 100%;

    .tags-page-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;

        &.empty {
            height: 100%;
        }

        .search-input {
            width: 100%;
        }

        .results {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 10px;
            padding-bottom: 20px;
            height: 100%;

            .empty-results {
                height: 100%;
                grid-column: 1 / -1;
                grid-row: 1 / -1;
                display: flex;
                justify-content: center;
                align-items: center;
            }

            .tag-card {
                display: flex;
                justify-content: space-between;
                gap: 10px;
                padding: 20px;
                border-radius: 10px;
                border: 1px solid $border-color;

                &:hover {
                    border-color: black;
                }

                .events-count {
                    font-size: 14px;
                    color: $text-color;
                }
            }
        }
    }
}
</style>
