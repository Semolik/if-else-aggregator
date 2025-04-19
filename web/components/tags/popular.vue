<template>
    <HomePageSection name="Популярные теги" :to="{ name: routesNames.tags }">
        <tags-list
            group
            :tags="popularTags"
            :linkBuilder="
                (tag) => ({
                    name: routesNames.tagsTagId,
                    params: { tag_id: tag.id },
                })
            "
        />
    </HomePageSection>
</template>
<script setup>
import { TagsService } from "@/client";
import { routesNames } from "@typed-router";
const popularTags = await TagsService.getPopularTagsTagsPopularGet();
</script>
