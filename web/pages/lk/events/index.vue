<template>
    <div class="organizer-events-page">
        <div class="organizer-events-results">
            <UBreadcrumb :items="sections" />
            <app-button
                active
                class="action"
                :to="{
                    name: routesNames.lk.eventsNew,
                    query: { counterpartyId },
                }"
            >
                Создать новое мероприятие
            </app-button>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск мероприятий"
                type="text"
                height="50px"
            />
            <div id="mobile-filters" class="mobile-filters"></div>
            <div class="results" v-auto-animate>
                <events-card
                    v-for="event in searchResults"
                    :key="event.id"
                    :event="event"
                    :is-organizer="true"
                    :to="{
                        name: routesNames.lk.eventId.index,
                        params: { event_id: event.id },
                    }"
                />

                <div v-if="!searchResults.length" class="empty-results">
                    <div class="text-lg text-gray-500">Ничего не найдено</div>
                </div>
            </div>
        </div>

        <div class="filters-wrapper">
            <ClientOnly>
                <teleport
                    v-if="mounted"
                    to="#mobile-filters"
                    :disabled="$viewport.isGreaterThan('xl')"
                >
                    <div class="filters">
                        <div
                            v-for="filter in filters"
                            :key="filter.value"
                            :class="[
                                'filters__item',
                                { active: selectedFilter === filter.value },
                            ]"
                            @click="
                                selectedFilter = filter.value;
                                resetPage();
                            "
                        >
                            {{ filter.name }}
                        </div>
                    </div>
                </teleport>
            </ClientOnly>
        </div>
    </div>
</template>

<script setup>
import { routesNames } from "@typed-router";
import { useInfiniteScroll } from "@vueuse/core";
import { CounterpartiesService } from "@/client";

const searchQuery = ref("");
const searchResults = ref([]);
const allResults = ref([]);
const filters = ref([
    { name: "Все", value: "all" },
    { name: "Предстоящие", value: "upcoming" },
    { name: "Текущие", value: "now" },
    { name: "Прошедшие", value: "past" },
]);
const { counterpartyId } = useRoute().query;
const counterparty =
    await CounterpartiesService.getCounterpartyFullInfoCounterpartiesIdFullInfoGet(
        counterpartyId
    );
useSeoMeta({
    title: `Мероприятия ${
        (counterparty.last_accepted_request || counterparty.last_request).name
    } `,
});
const sections = [
    ...inject("sections"),
    {
        label: (counterparty.last_accepted_request || counterparty.last_request)
            .name,
        to: {
            name: routesNames.lk.organizations.id.index,
            params: { id: counterpartyId },
        },
    },
    {
        label: "Мероприятия",
        to: { name: routesNames.lk.events, query: { counterpartyId } },
    },
];
provide("sections", sections);
const selectedFilter = ref(filters.value[0].value);

const page = ref(1);
const mounted = ref(false);

onMounted(() => {
    mounted.value = true;
});

const hasMore = ref(true);
const isLoading = ref(false);

const fetchEvents = async (page, type) => {
    return await CounterpartiesService.getEventsCounterpartiesCounterpartyIdEventsGet(
        counterpartyId,
        page,
        searchQuery.value,
        type
    );
};

const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;
    try {
        isLoading.value = true;
        const data = await fetchEvents(page.value, selectedFilter.value);

        if (!data || data.length === 0) {
            if (page.value === 1) {
                searchResults.value = [];
            }
            hasMore.value = false;
            return;
        }
        allResults.value = [...allResults.value, ...data];
        searchResults.value = allResults.value;
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке мероприятий:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};

const resetPage = () => {
    page.value = 1;
    allResults.value = [];
    hasMore.value = true;
    loadMore();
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

watch(
    [searchQuery, selectedFilter],
    ([query, filter], [oldQuery, oldFilter]) => {
        if (filter !== oldFilter || query !== oldQuery) {
            resetPage();
        }
    }
);
</script>

<style lang="scss" scoped>
.organizer-events-page {
    display: grid;
    grid-template-columns: 1fr 300px;
    padding: 10px;
    gap: 20px;
    width: 100%;
    @include sm(true) {
        gap: 10px;
    }
    @include xxl(true) {
        grid-template-columns: 1fr;
        padding: 0;
    }
    .mobile-filters {
        &:empty {
            display: none;
        }
        display: flex;
        .filters {
            position: relative;
            flex-direction: row;
            flex-wrap: wrap;
            width: 100%;
            .filters__item {
                flex-grow: 1;
                padding: 8px 20px;
                text-align: center;
            }
        }
    }
    .organizer-events-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
        .search-input {
            width: 100%;
        }
        .results {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            &:not(:has(.empty-results)) {
                grid-template-rows: min-content;
            }
            column-gap: 10px;
            row-gap: 20px;
            padding-bottom: 20px;
            height: 100%;
            .empty-results {
                grid-column: 1 / -1;
                grid-row: 1 / -1;
                height: 100%;
                display: flex;
                justify-content: center;
                align-items: center;
            }
        }
    }
    .filters {
        position: fixed;
        padding: 10px;
        border: 1px solid $border-color;
        border-radius: 10px;
        min-width: 300px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        .filters__item {
            padding: 10px;
            border-radius: 10px;
            cursor: pointer;
            user-select: none;
            &.active {
                background-color: black;
                color: white;
            }
            &:not(.active):hover {
                background-color: rgba(0, 0, 0, 0.05);
            }
        }
    }
    .filters-wrapper {
        position: relative;
    }
}
</style>
