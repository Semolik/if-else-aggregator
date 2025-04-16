<template>
    <div class="events-invitations-page">
        <div class="events-invitations-page-results">
            <div id="mobile-filters" class="mobile-filters"></div>
            <div class="results" v-auto-animate>
                {{ results }}
                <div v-if="!results.length" class="empty-results">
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
import { EventInvitationsService } from "@/client";

const results = ref([]);
const filters = ref([
    { name: "Входящие приглашения", value: "pending" },
    { name: "Исходящие приглашения", value: "sent" },
    { name: "Принятые приглашения", value: "accepted" },
    { name: "Отклоненные приглашения", value: "rejected" },
]);

const selectedFilter = ref(filters.value[1].value);

const page = ref(1);
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});

const fetch = async (page, type) => {
    if (["accepted", "pending", "rejected"].includes(type)) {
        return await EventInvitationsService.getEventInvitationsEventsInvitationsGet(
            type,
            page
        );
    } else {
        return await EventInvitationsService.getSentEventInvitationsEventsInvitationsSentGet(
            page
        );
    }
};

const hasMore = ref(true);
const isLoading = ref(false);

const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data = await fetch(page.value, selectedFilter.value);

        if (!data || data.length === 0) {
            if (page.value === 1) {
                results.value = [];
            }
            hasMore.value = false;
            return;
        }
        results.value = [...results.value, ...data];
        results.value = results.value;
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
    results.value = [];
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
</script>
<style lang="scss" scoped>
.events-invitations-page {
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
    .events-invitations-page-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;

        .search-input {
            width: 100%;

            @include sm {
                margin-bottom: 10px;
            }
        }

        .results {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
            gap: 10px;
            padding-bottom: 20px;
            height: 100%;
            &:not(:has(.empty-results)) {
                grid-template-rows: min-content;
            }
            .empty-results {
                grid-column: 1 / -1;
                display: flex;
                justify-content: center;
                align-items: center;
            }
            .user-card {
                .field-action {
                    background-color: black;
                    width: 100%;
                    font-size: 14px;
                    padding: 5px 10px;
                    border-radius: 10px;
                    color: white;
                    text-align: center;

                    &:hover {
                        background-color: hsl(0, 0%, 20%);
                    }
                }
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
