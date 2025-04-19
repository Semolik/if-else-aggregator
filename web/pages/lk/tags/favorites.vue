<template>
    <div class="tags-page">
        <div class="page-head">Избранные теги</div>
        <div :class="['tags-page-results', { empty: !allResults.length }]">
            <tags-list
                :tags="allResults"
                :linkBuilder="
                    (tag) => ({
                        name: routesNames.tagsTagId,
                        params: { tag_id: tag.id },
                    })
                "
            />
        </div>
    </div>
</template>

<script setup>
import { TagsService } from "@/client";
import { routesNames } from "@typed-router";
const allResults = ref(await TagsService.getFavoriteTagsTagsFavoritesGet());
</script>
<style lang="scss" scoped>
.tags-page {
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    width: 100%;

    .page-head {
        font-size: 25px;
        font-weight: bold;
    }

    .tags-page-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;

        &.empty {
            height: 100%;
        }
    }
}
</style>
