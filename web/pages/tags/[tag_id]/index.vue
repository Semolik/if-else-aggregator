<template>
    <div :class="['tag-page', { 'full-h': !tagEvents.length }]">
        <UBreadcrumb :items="sections" />
        <div class="head">
            <div class="name">
                Мероприятия по тегу:
                {{ tag.name }}
            </div>
            <div
                :class="['favorite', { active: is_favorite }]"
                v-click-logined="toggleFavorite"
            >
                <div class="incons-wrapper">
                    <Icon name="material-symbols:favorite" class="active" />
                    <Icon
                        name="material-symbols:favorite-outline"
                        class="inactive"
                    />
                </div>
            </div>
            <app-button
                class="favorite-button"
                active
                :outline="!is_favorite"
                v-click-logined="toggleFavorite"
            >
                {{
                    is_favorite
                        ? "Удалить из избранного"
                        : "Добавить в избранное"
                }}
            </app-button>
        </div>
        <div class="description">
            {{ tag.description }}
        </div>
        <div class="results" v-auto-animate>
            <events-card
                v-for="event in tagEvents"
                :key="event.id"
                :event="event"
                :to="{
                    name: routesNames.eventsEventId,
                    params: { event_id: event.id },
                }"
            />
        </div>
        <div v-if="!tagEvents.length" class="empty">
            <div class="text-lg text-gray-500">Ничего не найдено</div>
        </div>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
import { TagsService } from "~/client";
const { tag_id } = useRoute().params;
const tag = ref(await TagsService.getTagByIdTagsTagIdGet(tag_id));
useSeoMeta({
    title: `${tag.value.name} | Теги`,
});
const sections = [
    { label: "Главная", to: { name: routesNames.index } },
    { label: "Теги", to: { name: routesNames.tags } },
    {
        label: tag.value.name,
        to: {
            name: routesNames.tagsTagId,
            params: { tag_id },
        },
    },
];
const page = ref(1);
const hasMore = ref(true);
const isLoading = ref(false);
const tagEvents = ref([]);
const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const events = await TagsService.getEventsByTagTagsTagIdEventsGet(
            tag_id,
            page.value
        );

        if (!events || events.length === 0) {
            hasMore.value = false;
            return;
        }
        tagEvents.value = [...tagEvents.value, ...events];
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};
onMounted(() => {
    useInfiniteScroll(
        document.querySelector(".default-layout__content"),
        () => loadMore(),
        {
            distance: 1080,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    );
});
const is_favorite = ref(tag.value.is_favorite);
watch(
    () => authStore.logined,
    async (value) => {
        tag.value = await TagsService.getTagByIdTagsTagIdGet(tag_id);
        is_favorite.value = tag.value.is_favorite;
    }
);
const toggleFavorite = async () => {
    try {
        is_favorite.value =
            await TagsService.setFavoriteStatusTagsTagIdFavoriteStatusPut(
                tag_id,
                !is_favorite.value
            );
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
    }
};
</script>
<style scoped lang="scss">
.tag-page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    width: 100%;
    height: 100%;

    .head {
        display: flex;
        justify-content: space-between;
        gap: 5px;

        .name {
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }
        @include md {
            .favorite-button {
                display: none;
            }
        }
        @include md(true) {
            flex-direction: column;
            gap: 10px;
            .favorite {
                display: none !important ;
            }
        }
        .favorite {
            width: 35px;
            height: 35px;
            border-radius: 8px;
            display: flex;
            justify-content: center;
            align-items: center;
            cursor: pointer;

            &.active .incons-wrapper {
                .active {
                    opacity: 1;
                }
                .inactive {
                    opacity: 0;
                }
            }
            &:not(.active) .incons-wrapper {
                .active {
                    opacity: 0;
                }
                .inactive {
                    opacity: 1;
                }
            }

            .incons-wrapper {
                width: 100%;
                height: 100%;
                display: flex;
                justify-content: center;
                align-items: center;
                position: relative;
                .iconify {
                    position: absolute;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    color: black;
                    opacity: 0;
                }
            }
        }
    }
    .description {
        font-size: 16px;
        color: $text-color-secondary;
        margin-top: 10px;
    }
    .results {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
        width: 100%;
        grid-template-rows: min-content;
        gap: 10px;
    }
    .empty {
        height: 100%;
        grid-column: 1 / -1;
        grid-row: 1 / -1;
        display: flex;
        justify-content: center;
        align-items: center;
    }
}
</style>
