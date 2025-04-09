<template>
    <div class="index-organization">
        <div class="head-line">
            <div class="name">
                {{
                    counterparty.last_accepted_request
                        ? counterparty.last_accepted_request.name
                        : counterparty.last_request.name
                }}
            </div>
            <UBadge
                color="danger"
                v-if="actualAcceptedStatus == false"
                class="badge"
            >
                Отклонено
            </UBadge>
            <UBadge
                color="warning"
                class="badge"
                v-if="actualAcceptedStatus == null"
            >
                На рассмотрении
            </UBadge>
            <UBadge
                color="success"
                class="badge"
                v-else-if="actualAcceptedStatus == true"
            >
                Принято
            </UBadge>
        </div>

        <organizations-all-fields :request="counterparty.last_request" />
        <div class="organization-page-selections">
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.lk.id.contacts,
                    params: { id },
                }"
            >
                Контакты
            </nuxt-link>
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.lk.id.requests,
                    params: { id },
                }"
            >
                Заявки на аккредитацию/обновление данных
            </nuxt-link>
        </div>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { CounterpartiesService } from "@/client";
const { id } = useRoute().params;
const counterparty =
    await CounterpartiesService.getCounterpartyFullInfoCounterpartiesIdFullInfoGet(
        id
    );
const actualAcceptedStatus =
    counterparty.last_accepted_request?.accepted ||
    counterparty.last_request.accepted;
</script>
<style lang="scss" scoped>
.index-organization {
    display: flex;
    flex-direction: column;
    gap: 10px;
    .head-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        .badge {
            height: 30px;
        }
        .name {
            font-size: 24px;
            font-weight: 600;
            color: $text-color;
            margin-bottom: 10px;
        }
    }

    .organization-page-selections {
        display: grid;
        grid-template-columns: repeat(2, 1fr);

        grid-template-rows: min-content;
        gap: 10px;
        max-width: 800px;
        width: 100%;
        border-radius: 20px;
        @include md(true) {
            grid-template-columns: 1fr;
        }
        .selection-link {
            padding: 20px;
            border-radius: 20px;
            border: 1px solid $border-color;
            color: $text-color;
            text-decoration: none;
            text-align: center;
            @include flex-center;

            &:hover {
                border-color: black;
            }
        }
    }
}
</style>
