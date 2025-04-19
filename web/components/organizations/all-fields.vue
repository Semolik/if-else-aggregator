<template>
    <div class="items-body">
        <div class="item">
            <div class="label">Тип</div>
            <div class="value">
                {{
                    request.counterparty_type == "LegalEntityAndOrganization"
                        ? "Юридическое лицо или организация"
                        : "Индивидуальный предприниматель"
                }}
            </div>
        </div>
        <div class="item">
            <div class="label">Сфера</div>
            <div class="value">
                {{ request.sphere.name }}
            </div>
        </div>
        <div class="item">
            <div class="label">Действительный адрес</div>
            <div class="value">
                {{ request.actual_address }}
            </div>
        </div>
        <div class="item">
            <div class="label">Юридический адрес</div>
            <div class="value">
                {{ request.legal_address }}
            </div>
        </div>
        <div class="item">
            <div class="label">ИНН</div>
            <div class="value">
                {{ request.inn }}
            </div>
        </div>
        <template
            v-if="request.counterparty_type == 'LegalEntityAndOrganization'"
        >
            <div class="item">
                <div class="label">КПП</div>
                <div class="value">
                    {{ request.legal_entity_or_organization.kpp }}
                </div>
            </div>
        </template>
        <template v-else>
            <b class="mt-3">Паспортные данные</b>
            <div class="row">
                <div class="column">
                    <div class="item">
                        <div class="label">Имя</div>
                        <div class="value">
                            {{ request.passport.first_name }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Фамилия</div>
                        <div class="value">
                            {{ request.passport.last_name }}
                        </div>
                    </div>
                    <div class="item" v-if="request.passport.patronymic">
                        <div class="label">Отчество</div>
                        <div class="value">
                            {{ request.passport.patronymic }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Дата рождения</div>
                        <div class="value">
                            {{ request.passport.birth_date.split("T")[0] }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Серия</div>
                        <div class="value">
                            {{ request.passport.passport_series }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Номер</div>
                        <div class="value">
                            {{ request.passport.passport_number }}
                        </div>
                    </div>
                </div>
                <div class="column">
                    <div class="item">
                        <div class="label">Кем выдан</div>
                        <div class="value">
                            {{ request.passport.passport_issued_by }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Дата выдачи</div>
                        <div class="value">
                            {{ request.passport.passport_date.split("T")[0] }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Код подразделения</div>
                        <div class="value">
                            {{ request.passport.passport_code }}
                        </div>
                    </div>
                    <div class="item">
                        <div class="label">Адрес регистрации</div>
                        <div class="value">
                            {{ request.passport.passport_address }}
                        </div>
                    </div>
                </div>
            </div>
        </template>
    </div>
</template>
<script setup>
defineProps({
    request: {
        type: Object,
        required: true,
    },
});
</script>
<style scoped lang="scss">
.items-body {
    display: flex;
    flex-direction: column;
    gap: 10px;
    .column {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
    }
    .row {
        display: flex;
        flex-direction: row;
        gap: 10px;

        @include md(true) {
            flex-direction: column;
        }
    }
    .item {
        display: flex;
        flex-direction: row;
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
</style>
