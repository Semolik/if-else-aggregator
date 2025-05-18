<template>
    <div class="organization-page">
        <NuxtPage />
    </div>
</template>
<script setup>
import { CounterpartiesService } from "~/client";
import { routesNames } from "@typed-router";
const { id } = useRoute().params;
const counterparty =
    await CounterpartiesService.getCounterpartyFullInfoCounterpartiesIdFullInfoGet(
        id
    );
provide("counterparty", counterparty);
provide("sections", [
    ...inject("sections"),
    {
        label: (counterparty.last_accepted_request || counterparty.last_request)
            .name,
        to: { name: routesNames.lk.organizations.id.index, params: { id } },
    },
]);
useSeoMeta({
    title: (counterparty.last_accepted_request || counterparty.last_request)
        .name,
});
</script>
<style lang="scss" scoped>
.organization-page {
    display: flex;
    flex-direction: column;
    @include md {
        padding: 10px;
    }
    width: 100%;
    gap: 20px;
}
</style>
