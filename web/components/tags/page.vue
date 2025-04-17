<template>
    <div class="tags-page">
        <div :class="['tags-page-results', { empty: !allResults.length }]">
            <app-button
                active
                class="action"
                :to="{ name: routesNames.lk.tagsCreate }"
                v-if="forModerator"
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
            <tags-list
                :tags="allResults"
                :linkBuilder="
                    (tag) =>
                        forModerator
                            ? {
                                  name: routesNames.lk.tagsIdEdit,
                                  params: { id: tag.id },
                              }
                            : {
                                  name: routesNames.tagsTagId,
                                  params: { tag_id: tag.id },
                              }
                "
            />
        </div>
    </div>
</template>

<script setup>
import { TagsService } from "@/client";
import { routesNames } from "@typed-router";
const searchQuery = ref("");
const allResults = ref([]);
defineProps({
    forModerator: {
        type: Boolean,
        default: false,
    },
});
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
    }
}
</style>
