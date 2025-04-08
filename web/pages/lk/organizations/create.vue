<template>
    <app-form maxWidth="800px">
        <app-input white label="Наименование" v-model="name" />
        <app-input white label="ИНН" v-model="inn" />
        <app-input white label="Юридический адрес" v-model="legalAddress" />
        <app-input white label="Фактический адрес" v-model="actualAddress" />
        <app-input
            white
            label="ОГРН или ОГРНИП"
            v-model="ogrn"
            :type="type === 'LegalEntityAndOrganization' ? 'number' : 'text'"
        />
        <UTabs
            color="neutral"
            :content="false"
            :items="types"
            class="w-full"
            v-model="type"
        />
        <template v-if="type === 'LegalEntityAndOrganization'">
            <app-input white label="КПП" v-model="kpp" />
        </template>
        <template v-else>
            <div class="passport">
                <div class="passport-group">
                    <app-input white label="Имя" v-model="passport.firstName" />
                    <app-input
                        white
                        label="Фамилия"
                        v-model="passport.lastName"
                    />
                    <app-input
                        white
                        label="Отчество"
                        v-model="passport.middleName"
                    />
                </div>
                <div class="passport-group">
                    <app-input
                        white
                        label="Дата рождения"
                        v-model="passport.birthDate"
                        type="date"
                    />
                    <app-input
                        white
                        label="Серия паспорта"
                        v-model="passport.passportSeries"
                    />
                    <app-input
                        white
                        label="Номер паспорта"
                        v-model="passport.passportNumber"
                    />
                </div>
                <div class="passport-group">
                    <app-input
                        white
                        label="Кем выдан"
                        v-model="passport.issuedBy"
                    />
                    <app-input
                        white
                        label="Дата выдачи"
                        v-model="passport.dateOfIssue"
                        type="date"
                    />
                    <app-input
                        white
                        label="Код подразделения"
                        v-model="passport.departmentCode"
                    />
                </div>
                <div class="passport-group">
                    <app-input
                        white
                        label="Адрес регистрации"
                        v-model="registrationAddress"
                    />
                </div>
            </div>
        </template>
        <app-button active>Отправить запрос</app-button>
    </app-form>
</template>
<script setup>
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
const name = ref("");
const inn = ref("");
const legalAddress = ref("");
const actualAddress = ref("");
const kpp = ref("");
const registrationAddress = ref("");
const type = ref(types.value[0].value);
const ogrn = ref("");
const passport = ref({
    series: "",
    number: "",
    issuedBy: "",
    dateOfIssue: "",
    departmentCode: "",
    registrationAddress: "",
});
const nameValid = computed(() => {
    return name.value.length > 0;
});
const innValid = computed(() => {
    if (type.value === "LegalEntityAndOrganization") {
        return inn.value.length === 10;
    } else {
        return inn.value.length === 12;
    }
});
const kppValid = computed(() => {
    if (type.value === "LegalEntityAndOrganization") {
        return kpp.value.length === 9;
    } else {
        return true;
    }
});
const legalAddressValid = computed(() => {
    return legalAddress.value.length > 0;
});
const actualAddressValid = computed(() => {
    return actualAddress.value.length > 0;
});
const ogrnValid = computed(() => {
    if (type.value === "LegalEntityAndOrganization") {
        return ogrn.value.length === 13;
    } else {
        return ogrn.value.length === 15;
    }
});
const registrationAddressValid = computed(() => {
    return registrationAddress.value.length > 0;
});

const passportValid = computed(() => {
    return (
        passport.value.firstName.length > 0 &&
        passport.value.lastName.length > 0 &&
        passport.value.middleName.length > 0 &&
        passport.value.birthDate.length > 0 &&
        passport.value.passportSeries.length > 0 &&
        passport.value.passportNumber.length > 0 &&
        passport.value.issuedBy.length > 0 &&
        passport.value.dateOfIssue.length > 0 &&
        passport.value.departmentCode.length > 0
    );
});
const formValid = computed(() => {
    return (
        nameValid.value &&
        innValid.value &&
        legalAddressValid.value &&
        actualAddressValid.value &&
        ogrnValid.value &&
        registrationAddressValid.value &&
        passportValid.value
    );
});
</script>
<style scoped lang="scss">
.passport {
    display: flex;
    flex-direction: column;

    gap: 20px;
    .passport-group {
        display: flex;
        gap: 20px;
        justify-content: space-between;

        @include xl(true) {
            flex-direction: column;
        }
    }
}
</style>
