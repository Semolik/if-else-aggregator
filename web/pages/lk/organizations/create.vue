<template>
    <app-form maxWidth="800px">
        <div class="input-group">
            <app-input
                white
                label="Наименование"
                v-model="name"
                :validator="nameValidator"
                @validationState="(state) => (nameIsValid = state)"
            />
            <app-input
                white
                label="ИНН"
                v-model="inn"
                :validator="innValidator"
                @validationState="(state) => (innIsValid = state)"
            />
        </div>
        <div class="input-group">
            <app-input
                white
                label="Юридический адрес"
                v-model="legalAddress"
                :validator="legalAddressValidator"
                @validationState="(state) => (legalAddressIsValid = state)"
            />
            <app-input
                white
                label="Фактический адрес"
                v-model="actualAddress"
                :validator="actualAddressValidator"
                @validationState="(state) => (actualAddressIsValid = state)"
            />
        </div>
        <div class="input-group">
            <app-input
                white
                :label="
                    type === 'LegalEntityAndOrganization' ? 'ОГРН' : 'ОГРНИП'
                "
                v-model="ogrn"
                :validator="ogrnValidator"
                @validationState="(state) => (ogrnIsValid = state)"
            />
            <app-input
                v-if="type === 'LegalEntityAndOrganization'"
                white
                label="КПП"
                v-model="kpp"
                :validator="kppValidator"
                @validationState="(state) => (kppIsValid = state)"
            />
        </div>
        <UTabs
            color="neutral"
            :content="false"
            :items="types"
            class="w-full"
            v-model="type"
        />

        <template v-if="type === 'IndividualEntrepreneur'">
            <div class="passport">
                <div class="input-group">
                    <app-input
                        white
                        label="Имя"
                        v-model="passportFirstName"
                        :validator="passportFirstNameValidator"
                        @validationState="
                            (state) => (passportFirstNameIsValid = state)
                        "
                    />
                    <app-input
                        white
                        label="Фамилия"
                        v-model="passportLastName"
                        :validator="passportLastNameValidator"
                        @validationState="
                            (state) => (passportLastNameIsValid = state)
                        "
                    />
                    <app-input
                        white
                        label="Отчество"
                        v-model="passportPatronymic"
                        :validator="passportPatronymicValidator"
                        @validationState="
                            (state) => (passportPatronymicIsValid = state)
                        "
                    />
                </div>
                <div class="input-group">
                    <app-input
                        white
                        label="Дата рождения"
                        type="date"
                        v-model="passportBirthDate"
                        :validator="passportBirthDateValidator"
                        @validationState="
                            (state) => (passportBirthDateIsValid = state)
                        "
                    />
                    <app-input
                        white
                        label="Серия паспорта"
                        :validator="passportSeriesValidator"
                        v-model="passportSeries"
                        @validationState="
                            (state) => (passportSeriesIsValid = state)
                        "
                    />
                    <app-input
                        white
                        label="Номер паспорта"
                        :validator="passportNumberValidator"
                        v-model="passportNumber"
                        @validationState="
                            (state) => (passportNumberIsValid = state)
                        "
                    />
                </div>
                <div class="input-group">
                    <app-input
                        white
                        label="Кем выдан"
                        v-model="passportIssuedBy"
                        :validator="passportIssuedByValidator"
                        @validationState="
                            (state) => (passportIssuedByIsValid = state)
                        "
                    />
                    <app-input
                        white
                        label="Дата выдачи"
                        type="date"
                        v-model="passportDateOfIssue"
                        :validator="passportDateOfIssueValidator"
                        @validationState="
                            (state) => (passportDateOfIssueIsValid = state)
                        "
                    />
                    <app-input
                        white
                        label="Код подразделения"
                        v-model="passportDepartmentCode"
                        :validator="passportDepartmentCodeValidator"
                        @validationState="
                            (state) => (passportDepartmentCodeIsValid = state)
                        "
                    />
                </div>
                <div class="input-group">
                    <app-input
                        white
                        label="Адрес регистрации"
                        v-model="passportRegistrationAddress"
                        :validator="passportRegistrationAddressValidator"
                        @validationState="
                            (state) => (legalAddressIsValid = state)
                        "
                    />
                </div>
            </div>
        </template>
        <div class="flex flex-col gap-1">
            <span class="text-neutral-500 text-sm">
                Прикрепить подтверждающие документы
            </span>
        </div>
        <app-input-files v-model="files" />
        <app-button :active="isValid" @click="sendRequest">
            Отправить запрос
        </app-button>
    </app-form>
</template>
<script setup>
import { CounterpartiesRequestsService } from "@/client";
import { routesNames } from "@typed-router";
const files = ref([]);
const types = ref([
    {
        label: "Юр. лицо или организация",
        value: "LegalEntityAndOrganization",
    },
    {
        label: "ИП",
        value: "IndividualEntrepreneur",
    },
]);
const isNumeric = (value) => {
    return /^[0-9]+$/.test(value);
};
const name = ref("");
const inn = ref("");
const legalAddress = ref("");
const actualAddress = ref("");
const kpp = ref("");
const type = ref(types.value[0].value);
const ogrn = ref("");

const nameValidator = () => {
    return name.value.length > 0;
};
const innValidator = (value) => {
    if (isNumeric(value) === false) {
        return false;
    }
    if (type.value === "LegalEntityAndOrganization") {
        return value.length === 10;
    } else {
        return value.length === 12;
    }
};
const ogrnValidator = (value) => {
    if (isNumeric(value) === false) {
        return false;
    }
    if (type.value === "LegalEntityAndOrganization") {
        return value.length === 13;
    } else {
        return value.length === 15;
    }
};
const kppValidator = (value) => {
    if (isNumeric(value) === false) {
        return false;
    }
    return value.length === 9;
};
const legalAddressValidator = (value) => {
    return value.length > 0;
};
const actualAddressValidator = (value) => {
    return value.length > 0;
};

const nameIsValid = ref(false);
const innIsValid = ref(false);
const legalAddressIsValid = ref(false);
const actualAddressIsValid = ref(false);
const kppIsValid = ref(false);
const ogrnIsValid = ref(false);

const passportFirstName = ref("");
const passportLastName = ref("");
const passportPatronymic = ref("");
const passportBirthDate = ref(new Date());
const passportSeries = ref("");
const passportNumber = ref("");
const passportIssuedBy = ref("");
const passportDateOfIssue = ref("");
const passportDepartmentCode = ref("");
const passportRegistrationAddress = ref("");
const passportFirstNameValidator = (value) => {
    console.log(value);
    return value.length > 0;
};
const passportLastNameValidator = (value) => {
    return value.length > 0;
};
const passportPatronymicValidator = (value) => {
    return value.length > 0;
};
const passportBirthDateValidator = (value) => {
    return !!value;
};
const passportSeriesValidator = (value) => {
    if (isNumeric(value) === false) {
        return false;
    }
    return value.length === 4;
};
const passportNumberValidator = (value) => {
    if (isNumeric(value) === false) {
        return false;
    }
    return value.length === 6;
};
const passportIssuedByValidator = (value) => {
    return value.length > 0;
};
const passportDateOfIssueValidator = (value) => {
    return !!value;
};
const passportDepartmentCodeValidator = (value) => {
    return value.length === 6;
};
const passportRegistrationAddressValidator = (value) => {
    return value.length > 0;
};

const passportFirstNameIsValid = ref(false);
const passportLastNameIsValid = ref(false);
const passportPatronymicIsValid = ref(false);
const passportBirthDateIsValid = ref(false);
const passportSeriesIsValid = ref(false);
const passportNumberIsValid = ref(false);
const passportIssuedByIsValid = ref(false);
const passportDateOfIssueIsValid = ref(false);
const passportDepartmentCodeIsValid = ref(false);

const passportIsValid = computed(() => {
    return (
        passportFirstNameIsValid.value &&
        passportLastNameIsValid.value &&
        passportPatronymicIsValid.value &&
        passportBirthDateIsValid.value &&
        passportSeriesIsValid.value &&
        passportNumberIsValid.value &&
        passportIssuedByIsValid.value &&
        passportDateOfIssueIsValid.value &&
        passportDepartmentCodeIsValid.value
    );
});
const { $toast, $router } = useNuxtApp();
const isValid = computed(() => {
    if (type.value === "LegalEntityAndOrganization") {
        return (
            nameIsValid.value &&
            innIsValid.value &&
            legalAddressIsValid.value &&
            actualAddressIsValid.value &&
            kppIsValid.value &&
            ogrnIsValid.value &&
            files.value.length > 0
        );
    } else {
        return (
            nameIsValid.value &&
            innIsValid.value &&
            legalAddressIsValid.value &&
            actualAddressIsValid.value &&
            ogrnIsValid.value &&
            passportIsValid.value &&
            files.value.length > 0
        );
    }
});
const sendRequest = async () => {
    console.log(files.value);
    if (!isValid.value) {
        return;
    }
    const data = {
        name: name.value,
        inn: inn.value,
        legal_address: legalAddress.value,
        actual_address: actualAddress.value,
        ogrn: ogrn.value,
        counterparty_type: type.value,
    };
    if (type.value === "IndividualEntrepreneur") {
        data.passport = {
            first_name: passportFirstName.value,
            last_name: passportLastName.value,
            patronymic: passportPatronymic.value,
            birth_date: passportBirthDate.value,
            passport_series: passportSeries.value,
            passport_number: passportNumber.value,
            passport_issued_by: passportIssuedBy.value,
            passport_date: passportDateOfIssue.value,
            passport_code: passportDepartmentCode.value,
            passport_address: passportRegistrationAddress.value,
        };
    } else {
        data.legal_entity_or_organization = {
            kpp: kpp.value,
        };
    }
    try {
        const request =
            await CounterpartiesRequestsService.createAccreditationRequestCounterpartiesRequestsPost(
                { counterparty: data, files: files.value }
            );
        $toast.success("Запрос успешно отправлен");
        $router.push({
            name: routesNames.lk.organizationsIdRequests,
            params: { id: request.counterparty_id },
        });
    } catch (error) {
        $toast.error(HandleOpenApiError(error).message);
    }
};
</script>
<style scoped lang="scss">
.input-group {
    display: flex;
    gap: 20px;
    justify-content: space-between;

    @include xl(true) {
        flex-direction: column;
    }
}
.passport {
    display: flex;
    flex-direction: column;

    gap: 20px;
}
</style>
