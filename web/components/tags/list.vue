<template>
    <div :class="['results', { group }]" v-auto-animate>
        <nuxt-link
            v-for="tag in tags"
            :key="tag.id"
            :to="linkBuilder(tag)"
            class="tag-card"
        >
            <div class="name">
                {{ tag.name }}
            </div>
            <div class="events-count">
                {{ tag.events_count }}
                {{
                    usePluralize(tag.events_count, [
                        "мероприятие",
                        "мероприятия",
                        "мероприятий",
                    ])
                }}
            </div>
        </nuxt-link>

        <div v-if="!tags.length" class="empty-results">
            <div class="text-lg text-gray-500">Ничего не найдено</div>
        </div>
    </div>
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
    &.group {
        @include md(true) {
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            .tag-card {
                display: flex;
                align-items: center;
                justify-content: center;
                text-align: center;
                padding: 10px;
                .events-count {
                    display: none;
                }
            }
        }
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
</style>
