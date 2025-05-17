<template>
    <div class="events-registration-page">
        <div class="events-registration-page-results">
            <registration-cancel-modal
                v-if="selectedCancelRegistration"
                :session="selectedCancelRegistration.session"
                :event="selectedCancelRegistration.session.event"
                v-model:open="selectedCancelRegistrationModalOpened"
                @deleted="
                    () => filterEventRegistration(selectedCancelRegistration)
                "
            />
            <div class="page-head">Регистрации на мероприятия</div>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск по мепроприятиям"
                type="text"
                height="50px"
            />
            <div id="mobile-filters" class="mobile-filters"></div>
            <div class="results" v-auto-animate>
                <events-card
                    :event="registration.session.event"
                    :to="{
                        name: routesNames.eventsEventId,
                        params: {
                            event_id: registration.session.event.id,
                        },
                    }"
                    coverAsLink
                    v-for="registration in allResults"
                >
                    <template #top>
                        <div class="session-info">
                            <div class="text-sm">
                                {{ getDate(registration.session.start_date) }},
                                {{ getTime(registration.session.start_date) }}
                            </div>
                            <UBadge
                                :color="statuses[registration.status].color"
                                class="whitespace-nowrap"
                            >
                                {{ statuses[registration.status].text }}
                            </UBadge>
                        </div>
                    </template>
                    <template #bottom v-if="!registration.session.is_passed">
                        <app-button
                            active
                            @click="
                                () => {
                                    selectedCancelRegistration = registration;
                                    selectedCancelRegistrationModalOpened = true;
                                }
                            "
                        >
                            Отменить регистрацию
                        </app-button>
                    </template>
                </events-card>
                <div v-if="!allResults.length" class="empty-results">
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
                            :class="[
                                'filters__item',
                                { active: selectedFilter === filter.value },
                            ]"
                            v-for="filter in filters"
                            :key="filter.value"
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
import { EventsSessionsRegistrationsService } from "@/client";
import { routesNames } from "@typed-router";

useSeoMeta({
    title: "Регистрации",
    description: "Регистрации на мероприятия",
});
const statuses = {
    pending: {
        color: "warning",
        text: "Ожидает подтверждения",
    },
    accepted: {
        color: "success",
        text: "Подтверждено",
    },
    rejected: {
        color: "error",
        text: "Отклонено",
    },
};
const selectedCancelRegistration = ref(null);
const selectedCancelRegistrationModalOpened = ref(false);

const filters = ref([
    { name: "Все", value: "all" },
    { name: "Предстоящие", value: "upcoming" },
    { name: "Проходят сегодня", value: "now" },
    { name: "Прошедшие", value: "past" },
]);
const allResults = ref([]);
const searchQuery = ref("");
const selectedFilter = ref(filters.value[1].value);

const page = ref(1);
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});

const fetch = async (page, type) => {
    return await EventsSessionsRegistrationsService.getMeEventsSessionsRegistrationsEventsSessionsRegistrationsMeGet(
        searchQuery.value,
        type,
        page
    );
};

const hasMore = ref(true);
const isLoading = ref(false);
const filterEventRegistration = (registration) => {
    allResults.value = allResults.value.filter(
        (item) => item.session.id !== registration.session.id
    );
};

const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data = await fetch(page.value, selectedFilter.value);

        if (!data || data.length === 0) {
            if (page.value === 1) {
                allResults.value = [];
            }
            hasMore.value = false;
            return;
        }
        allResults.value = [...allResults.value, ...data];
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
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
.events-registration-page {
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
    .events-registration-page-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
        .page-head {
            font-size: 25px;
            font-weight: bold;
        }

        .search-input {
            width: 100%;

            @include sm {
                margin-bottom: 10px;
            }
        }

        .results {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            @include md(true) {
                grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            }
            gap: 10px;
            padding-bottom: 20px;
            height: 100%;
            &:not(:has(.empty-results)) {
                grid-template-rows: min-content;
            }
            .session-info {
                display: flex;
                align-items: center;
                gap: 10px;
                padding: 10px;
                border-radius: 10px;
                justify-content: space-between;

                border: 1px solid $tertiary-bg;
            }

            .empty-results {
                grid-column: 1 / -1;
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
        height: min-content;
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
