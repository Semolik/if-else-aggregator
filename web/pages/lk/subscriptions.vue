<template>
    <div class="organizations-page">
        <div class="organizations-page-results">
            <div class="page-head">
                Подписки на организаторов
                <Icon name="material-symbols:notifications-active" />
            </div>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск по организаторам"
                type="text"
                height="50px"
            />
            <list
                :items="searchResults"
                :linkBuilder="
                    (counterparty) => ({
                        name: routesNames.organizationsOrganizationId,
                        params: { organization_id: counterparty.id },
                    })
                "
                :get-name="
                    (counterparty) => counterparty.last_accepted_request?.name
                "
            />
        </div>
    </div>
</template>

<script setup>
import { CounterpartiesService } from "@/client";
import { routesNames } from "@typed-router";
useSeoMeta({
    title: "Подписки на организаторов",
});
const searchQuery = ref("");
const searchResults = ref([]);
const allResults = ref([]);

const page = ref(1);

const hasMore = ref(true);
const isLoading = ref(false);

const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data =
            await CounterpartiesService.getCounterpartySubscriptionsCounterpartiesSubscriptionsGet(
                searchQuery.value,
                page.value
            );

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

watch(searchQuery, () => {
    resetPage();
});
</script>
<style lang="scss" scoped>
.organizations-page {
    display: flex;
    flex-direction: column;
    padding: 10px;
    gap: 20px;
    .page-head {
        font-size: 25px;
        display: flex;
        align-items: center;
        gap: 10px;

        font-weight: bold;
    }
    width: 100%;
    @include sm(true) {
        gap: 10px;
    }

    .organizations-page-results {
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
    }
}
</style>
