<template>
    <div class="category-page" ref="scrollContainer">
        <UBreadcrumb :items="sections" />
        <div class="head">
            <div class="name">
                Мероприятия по категории:
                {{ category.name }}
            </div>
        </div>
        <div class="description">
            {{ category.description }}
        </div>
        <USelect v-model="orderMode" :items="items" class="sm:w-40 w-full" />

        <div class="results">
            <events-card
                v-for="event in categoryEvents"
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
import { routesNames } from "@typed-router";
import { CategoriesService } from "~/client";
const { category_id } = useRoute().params;
const category = ref(
    await CategoriesService.getCategoryCategoriesCategoryIdGet(category_id)
);
useSeoMeta({
    title: `${category.value.name} | Категории`,
});
const orderMode = ref("popularity");
const items = [
    {
        label: "По дате",
        value: "date",
    },
    {
        label: "По популярности",
        value: "popularity",
    },
];
const parent = category.value.parent_id
    ? await CategoriesService.getCategoryCategoriesCategoryIdGet(
          category.value.parent_id
      )
    : null;
const sections = computed(() => [
    { label: "Главная", to: { name: routesNames.index } },
    { label: "Cферы", to: { name: routesNames.spheres } },
    ...(parent
        ? [
              {
                  label: parent.name,
                  to: {
                      name: routesNames.spheresSphereId,
                      params: { sphere_id: parent.id },
                  },
              },
          ]
        : []),

    {
        label: category.value.name,
        to: {
            name: routesNames.categoriesCategoryId,
            params: { category_id },
        },
    },
]);
const page = ref(1);
const hasMore = ref(true);
const isLoading = ref(false);
const categoryEvents = ref([]);
const scrollContainer = ref(null);
const loadMore = async (replace) => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data =
            await CategoriesService.getCategoryEventsCategoriesCategoryIdEventsGet(
                category_id,
                page.value,
                orderMode.value
            );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                categoryEvents.value = [];
            }
            hasMore.value = false;
            return;
        }
        if (replace) {
            categoryEvents.value = data;
        } else {
            categoryEvents.value = [...categoryEvents.value, ...data];
        }
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};

let resetScroll = false;
const resetedState = ref(false);
onMounted(() => {
    resetScroll = useInfiniteScroll(
        scrollContainer,
        (e) => {
            if (resetedState.value) {
                resetedState.value = false;
                loadMore(true);
            } else {
                loadMore(false);
            }
        },
        {
            distance: 2000,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    ).reset;
});

watch(orderMode, () => {
    page.value = 1;
    hasMore.value = true;
    resetedState.value = true;
    categoryEvents.value = [];
    resetScroll();
});
</script>
<style scoped lang="scss">
.category-page {
    padding: 20px;
    height: 100%;
    overflow: auto;
    display: flex;
    flex-direction: column;
    gap: 10px;
    width: 100%;

    .head {
        display: flex;
        justify-content: space-between;
        gap: 5px;

        .name {
            font-size: 24px;
            font-weight: bold;
            color: #333;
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
}
</style>
