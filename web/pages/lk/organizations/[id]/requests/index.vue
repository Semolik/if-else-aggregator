<template>
    <div class="organizations-page">
        <UBreadcrumb :items="sections" />
        <app-button
            class="add-button"
            active
            :to="{ name: routesNames.lk.organizations.id.requestsNew }"
        >
            Создать запрос
        </app-button>
        <organizations-request-card
            v-for="(request, index) in requests"
            :key="index"
            :request="request"
        />
    </div>
</template>
<script setup>
import { CounterpartiesRequestsService } from "@/client";
import { routesNames } from "@typed-router";
const requests = ref([]);
const page = ref(0);
const showMore = ref(false);
const fetchNextPage = async () => {
    page.value++;
    const response =
        await CounterpartiesRequestsService.getCounterpartiesRequestsCounterpartiesRequestsMyGet(
            page.value
        );
    requests.value.push(...response);
    showMore.value = !response.length;
};
const { id } = useRoute().params;
const sections = [
    ...inject("sections"),
    {
        label: "Заявки на аккредитацию",
        to: { name: routesNames.lk.organizations.id.requests, params: { id } },
    },
];
await fetchNextPage();
</script>
<style lang="scss" scoped>
.organizations-page {
    display: flex;
    flex-direction: column;
    padding: 10px;
    width: 100%;
    gap: 20px;
}
</style>
