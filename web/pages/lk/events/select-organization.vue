<template>
    <div class="organizations-page">
        <div class="headline">Выберите организацию</div>
        <div class="links">
            <nuxt-link
                v-for="organization in acceptedOrganizations"
                :key="organization.id"
                :to="{
                    name: routesNames.lk.events,
                    query: {
                        counterpartyId: organization.id,
                    },
                }"
                class="organization-card"
            >
                {{
                    (
                        organization.last_accepted_request ||
                        organization.last_request
                    ).name
                }}
            </nuxt-link>
        </div>
    </div>
</template>
<script setup>
import { CounterpartiesService } from "~/client";
import { routesNames } from "@typed-router";
const acceptedOrganizations =
    await CounterpartiesService.getMyAcceptedCounterpartiesCounterpartiesMyAcceptedGet();
useSeoMeta({
    title: "Выбор организации",
    description: "Выберите организацию для просмотра мероприятий",
});
const router = useRouter();
if (acceptedOrganizations.length === 1) {
    router.push({
        name: routesNames.lk.events,
        query: {
            counterpartyId: acceptedOrganizations[0].id,
        },
    });
}
</script>
<style lang="scss" scoped>
.organizations-page {
    padding: 10px;
    gap: 20px;
    width: 100%;

    .headline {
        font-size: 24px;
        font-weight: 600;
        margin-bottom: 10px;
    }

    .links {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 10px;
        width: 100%;

        .organization-card {
            display: flex;
            justify-content: space-between;
            gap: 10px;
            padding: 20px;
            border-radius: 10px;
            border: 1px solid $border-color;

            &:hover {
                border-color: black;
            }
        }
    }
}
</style>
