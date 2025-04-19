<template>
    <list :link-builder="linkBuilder" :items="tags" :group="group">
        <template #item="{ item }">
            <div class="events-count">
                {{ item.events_count }}
                {{
                    usePluralize(item.events_count, [
                        "мероприятие",
                        "мероприятия",
                        "мероприятий",
                    ])
                }}
            </div>
        </template>
    </list>
</template>
<script setup>
import { routesNames } from "@typed-router";
defineProps({
    tags: {
        type: Array,
        default: () => [],
    },
    linkBuilder: {
        type: Function,
        default: () => (tag) => ({
            name: routesNames.tagsTagId,
            params: { tag_id: tag.id },
        }),
    },
    group: {
        type: Boolean,
        default: false,
    },
});
</script>
<style scoped lang="scss">
.events-count {
    font-size: 14px;
    white-space: nowrap;
    color: $text-color;

    @include md(true) {
        display: none;
    }
}
</style>
