<template>
    <div class="friends-page">
        <div class="friends-page-results">
            <div class="page-head">Друзья</div>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск друзей"
                type="text"
                height="50px"
            />
            <div id="mobile-filters" class="mobile-filters"></div>
            <div class="results" v-auto-animate>
                <user-card
                    v-for="user in searchResults"
                    :key="user.id"
                    :user="user"
                    class="user-card"
                >
                    <div class="field-action">Открыть профиль</div>
                </user-card>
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
import { UsersService } from "@/client";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
useSeoMeta({
    title: "Друзья",
    description: "Друзья",
});
const searchQuery = ref("");
const searchResults = ref([]);
const allResults = ref([]);
const filters = ref([
    { name: "Мои друзья", value: "friends" },
    { name: "Заявки в друзья", value: "invites" },
    { name: "Исходящие заявки", value: "outgoing" },
    { name: "Поиск новых друзей", value: "search" },
]);

const selectedFilter = ref(filters.value[3].value);

const page = ref(1);
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});

const fetch = async (page, type) => {
    if (type === "friends") {
        return await UsersService.getFriendsUsersFriendsGet(
            searchQuery.value,
            page
        );
    } else if (type === "invites") {
        return await UsersService.getFriendsInvitationsUsersFriendsInvitationsGet(
            searchQuery.value,
            "received",
            page
        );
    } else if (type === "outgoing") {
        return await UsersService.getFriendsInvitationsUsersFriendsInvitationsGet(
            searchQuery.value,
            "sent",
            page
        );
    } else if (type === "search") {
        return await UsersService.searchUsersUsersSearchGet(
            searchQuery.value,
            page,
            true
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
                searchResults.value = [];
            }
            hasMore.value = false;
            return;
        }
        allResults.value = [...allResults.value, ...data];
        searchResults.value = allResults.value;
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
.friends-page {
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
    .page-head {
        font-size: 25px;
        font-weight: bold;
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
    .friends-page-results {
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
            grid-template-rows: min-content;

            @include sm(true) {
                grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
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
