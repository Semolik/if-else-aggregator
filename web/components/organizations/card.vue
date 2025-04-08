<template>
    <nuxt-link class="counterparty-item" :to="to">
        <div class="item-head">
            <div class="item-name">
                {{
                    counterparty.last_accepted_request
                        ? counterparty.last_accepted_request.name
                        : counterparty.last_request.name
                }}
            </div>
            <UBadge
                color="danger"
                v-if="counterparty.last_request.accepted == false"
            >
                Отклонено
            </UBadge>
            <UBadge
                color="warning"
                v-if="counterparty.last_request.accepted == null"
            >
                На рассмотрении
            </UBadge>
            <UBadge
                color="success"
                v-else-if="counterparty.last_request.accepted == true"
            >
                Принято
            </UBadge>
        </div>
        <div class="items-body">
            <div class="item">
                <div class="label">Тип</div>
                <div class="value">
                    {{
                        counterparty.last_request.counterparty_type ==
                        "LegalEntityAndOrganization"
                            ? "Юридическое лицо или организация"
                            : "Индивидуальный предприниматель"
                    }}
                </div>
            </div>
            <div class="item">
                <div class="label">Действительный адрес</div>
                <div class="value">
                    {{ counterparty.last_request.actual_address }}
                </div>
            </div>
            <div class="item">
                <div class="label">Юридический адрес</div>
                <div class="value">
                    {{ counterparty.last_request.legal_address }}
                </div>
            </div>
            <div class="item">
                <div class="label">ИНН</div>
                <div class="value">
                    {{ counterparty.last_request.inn }}
                </div>
            </div>
        </div>
    </nuxt-link>
</template>

<script setup>
const { counterparty } = defineProps({
    counterparty: Object,
    to: {
        type: Object,
    },
});
</script>
<style lang="scss" scoped>
.counterparty-item {
    border-radius: 20px;
    padding: 10px;
    border: 1px solid $border-color;
    display: flex;
    flex-direction: column;
    width: 100%;
    gap: 10px;
    cursor: pointer;

    &:hover {
        border-color: black;
    }
    .item-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
    }
    .items-body {
        display: flex;
        flex-direction: column;
        gap: 10px;
        .item {
            display: flex;

            align-items: center;
            gap: 5px;
            .label {
                font-size: 14px;
                font-weight: 500;
                font-weight: 600;
                &:after {
                    content: ":";
                }
            }
            .value {
                font-size: 14px;

                font-weight: 400;
            }
        }
    }
}
</style>
