<template>
    <div class="organizations-page">
        <app-button
            class="add-button"
            active
            :to="{
                name: routesNames.lk.organizations.create,
            }"
        >
            Создать организацию
        </app-button>
        <organizations-card
            v-for="(counterparty, index) in counterparties"
            :key="index"
            :counterparty="counterparty"
            :to="{
                name: routesNames.lk.organizations.id.index,
                params: { id: counterparty.id },
            }"
        />
    </div>
</template>
<script setup>
import { CounterpartiesService } from "@/client";
import { routesNames } from "@typed-router";
const counterparties =
    await CounterpartiesService.getMyCounterpartiesCounterpartiesMyGet();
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
