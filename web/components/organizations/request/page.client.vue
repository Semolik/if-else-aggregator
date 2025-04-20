<template>
    <app-form maxWidth="800px" :headline="headline">
        <div
            :class="['warning', { hide: !dataIsEqualLastRequest }]"
            v-if="!requestEditId"
        >
            Введите данные отличающиеся от прошлого запроса
        </div>
        <OrganizationsRequestBadge
            :status="counterpartyRequest.accepted"
            v-if="requestEditId"
            view
        />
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
        <app-input
            white
            :label="type === 'LegalEntityAndOrganization' ? 'ОГРН' : 'ОГРНИП'"
            v-model="ogrn"
            :validator="ogrnValidator"
            @validationState="(state) => (ogrnIsValid = state)"
        />
        <div class="input-group">
            <div class="flex flex-col gap-1 w-full">
                <div class="event-form-label">Выберите сферу</div>
                <USelectMenu
                    v-model="selectedSphere"
                    :items="spheres"
                    :class="[
                        'w-full h-[40px]',
                        'event-form-select',
                        { error: !sphereIsValid },
                    ]"
                    color="neutral"
                    @update:open="
                        (isOpen) => {
                            if (!isOpen) {
                                validateSpheres();
                            }
                        }
                    "
                    :search-input="{
                        placeholder: 'Поиск cферы',
                    }"
                />
            </div>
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
            v-if="!counterpartyRequest && !requestEditId"
        />

        <template v-if="type === 'IndividualEntrepreneur'">
            <div class="flex flex-col gap-1">
                <span class="text-neutral-500 text-sm"> Данные паспорта </span>
            </div>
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

                    <div class="patronymic">
                        <app-input
                            white
                            label="Отчество"
                            v-model="passportPatronymic"
                            :validator="passportPatronymicValidator"
                            :disabled="noPatronymic"
                            @validationState="
                                (state) => (passportPatronymicIsValid = state)
                            "
                        />
                        <UCheckbox
                            label="Нет отчества"
                            v-model="noPatronymic"
                            color="neutral"
                        />
                    </div>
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
        <template v-if="!requestEditId">
            <div class="flex flex-col gap-1">
                <span class="text-neutral-500 text-sm">
                    Прикрепить подтверждающие документы
                </span>
            </div>
            <app-input-files v-model="files" />
        </template>
        <OrganizationsRequestFiles v-else :files="counterpartyRequest.files" />

        <div class="flex flex-col gap-1" v-if="requestEditId">
            <span class="text-neutral-500 text-sm">
                Статус заявки {{ requestAcceptChanged ? " (изменено)" : "" }}
            </span>
            <UTabs
                color="neutral"
                :content="false"
                :items="AcceptTypes"
                class="w-full"
                v-model="selectedAcceptType"
            />
        </div>

        <app-button :active="buttonActive" @click="sendRequest">
            {{ requestEditId ? "Сохранить" : "Отправить запрос" }}
        </app-button>
    </app-form>
</template>
<script setup>
import {
    CounterpartiesService,
    CounterpartiesRequestsService,
    CategoriesService,
} from "@/client";
import { routesNames } from "@typed-router";
const { counterpartyId, requestEditId } = defineProps({
    counterpartyId: {
        type: String,
        required: false,
    },
    requestEditId: {
        type: String,
        required: false,
    },
});
const AcceptTypes = [
    {
        label: "Принято",
        value: "accepted",
    },
    {
        label: "На рассмотрении",
        value: "pending",
    },
    {
        label: "Отклонено",
        value: "rejected",
    },
];
const selectedAcceptType = ref(AcceptTypes[1]);

const headline = ref("Запрос на аккредитацию");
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
const spheres = ref(
    (await CategoriesService.getCategoriesCategoriesGet()).map((sphere) => ({
        value: sphere.id,
        label: sphere.name,
    }))
);
const selectedSphere = ref(null);
const name = ref("");
const inn = ref("");
const legalAddress = ref("");
const actualAddress = ref("");
const kpp = ref("");
const type = ref(types.value[0].value);
const ogrn = ref("");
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
const counterpartyRequest = ref(null);
const noPatronymic = ref(false);

const nameIsValid = ref(false);
const innIsValid = ref(false);
const legalAddressIsValid = ref(false);
const actualAddressIsValid = ref(false);
const kppIsValid = ref(false);
const ogrnIsValid = ref(false);
const sphereIsValid = ref(false);

const passportFirstNameIsValid = ref(false);
const passportLastNameIsValid = ref(false);
const passportPatronymicIsValid = ref(false);
const passportBirthDateIsValid = ref(false);
const passportSeriesIsValid = ref(false);
const passportNumberIsValid = ref(false);
const passportIssuedByIsValid = ref(false);
const passportDateOfIssueIsValid = ref(false);
const passportDepartmentCodeIsValid = ref(false);

watch(noPatronymic, (newValue) => {
    if (newValue) {
        passportPatronymic.value = "";
        passportPatronymicIsValid.value = true;
    } else {
        passportPatronymicIsValid.value = false;
    }
});

const getAcceptValue = (status) => {
    var value;
    switch (status) {
        case false:
            value = "rejected";
            break;
        case null:
            value = "pending";
            break;
        case true:
            value = "accepted";
            break;
    }
    return value;
};
const acceptValueToStatus = (value) => {
    var status;
    switch (value) {
        case "rejected":
            status = false;
            break;
        case "pending":
            status = null;
            break;
        case "accepted":
            status = true;
            break;
    }
    return status;
};

const setDataFromRequest = (request) => {
    name.value = request.name;
    type.value = request.counterparty_type;
    inn.value = request.inn;
    legalAddress.value = request.legal_address;
    actualAddress.value = request.actual_address;
    ogrn.value = request.ogrn;
    selectedAcceptType.value = getAcceptValue(request.accepted);
    nameIsValid.value = true;
    innIsValid.value = true;
    legalAddressIsValid.value = true;
    actualAddressIsValid.value = true;
    ogrnIsValid.value = true;
    sphereIsValid.value = true;
    selectedSphere.value = {
        label: request.sphere.name,
        value: request.sphere.id,
    };
    if (request.counterparty_type === "IndividualEntrepreneur") {
        passportFirstName.value = request.passport.first_name;
        passportLastName.value = request.passport.last_name;
        passportPatronymic.value = request.passport.patronymic;
        passportBirthDate.value = request.passport.birth_date.split("T")[0];
        passportSeries.value = request.passport.passport_series;
        passportNumber.value = request.passport.passport_number;
        passportIssuedBy.value = request.passport.passport_issued_by;
        passportDateOfIssue.value =
            request.passport.passport_date.split("T")[0];
        passportDepartmentCode.value = request.passport.passport_code;
        passportRegistrationAddress.value = request.passport.passport_address;
        noPatronymic.value = passportPatronymic.value === null;
        passportFirstNameIsValid.value = true;
        passportLastNameIsValid.value = true;
        passportPatronymicIsValid.value = true;
        passportBirthDateIsValid.value = true;
        passportSeriesIsValid.value = true;
        passportNumberIsValid.value = true;
        passportIssuedByIsValid.value = true;
        passportDateOfIssueIsValid.value = true;
        passportDepartmentCodeIsValid.value = true;
    } else {
        kpp.value = request.legal_entity_or_organization.kpp;
        kppIsValid.value = true;
    }
};
if (counterpartyId) {
    const counterparty =
        await CounterpartiesService.getCounterpartyFullInfoCounterpartiesIdFullInfoGet(
            counterpartyId
        );
    setDataFromRequest(counterparty.last_request);
    counterpartyRequest.value =
        counterparty.last_accepted_request ?? counterparty.last_request;
    headline.value = `Запрос на аккредитацию ${counterpartyRequest.value.name}`;
}
if (requestEditId) {
    const request =
        await CounterpartiesRequestsService.getCounterpartyRequestCounterpartiesRequestsIdGet(
            requestEditId
        );
    counterpartyRequest.value = request;
    setDataFromRequest(request);
    headline.value = `Запрос на аккредитацию ${request.name}`;
}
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
watch(type, () => {
    ogrnIsValid.value = ogrnValidator(ogrn.value);
});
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

const passportFirstNameValidator = (value) => {
    return value.length > 0;
};
const passportLastNameValidator = (value) => {
    return value.length > 0;
};
const passportPatronymicValidator = (value) => {
    if (noPatronymic.value) return true;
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
const validateSpheres = () => {
    if (selectedSphere.value) {
        sphereIsValid.value = true;
    } else {
        sphereIsValid.value = false;
    }
};
watch(selectedSphere, () => {
    validateSpheres();
});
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
const requestAcceptChanged = computed(() => {
    if (!counterpartyRequest.value) return;
    return (
        getAcceptValue(counterpartyRequest.value.accepted) !==
        selectedAcceptType.value
    );
});
const dataIsEqualLastRequest = computed(() => {
    if (counterpartyRequest.value) {
        return (
            name.value === counterpartyRequest.value.name &&
            inn.value === counterpartyRequest.value.inn &&
            legalAddress.value === counterpartyRequest.value.legal_address &&
            actualAddress.value === counterpartyRequest.value.actual_address &&
            ogrn.value === counterpartyRequest.value.ogrn &&
            selectedSphere.value?.value ===
                counterpartyRequest.value.sphere.id &&
            (type.value === "LegalEntityAndOrganization"
                ? kpp.value === counterpartyRequest.value.kpp
                : passportFirstName.value ===
                      counterpartyRequest.value.passport.first_name &&
                  passportLastName.value ===
                      counterpartyRequest.value.passport.last_name &&
                  passportPatronymic.value ===
                      (noPatronymic.value
                          ? ""
                          : counterpartyRequest.value.passport.patronymic) &&
                  passportBirthDate.value ===
                      counterpartyRequest.value.passport.birth_date.split(
                          "T"
                      )[0] &&
                  passportSeries.value ===
                      counterpartyRequest.value.passport.passport_series &&
                  passportNumber.value ===
                      counterpartyRequest.value.passport.passport_number &&
                  passportIssuedBy.value ===
                      counterpartyRequest.value.passport.passport_issued_by &&
                  passportDateOfIssue.value ===
                      counterpartyRequest.value.passport.passport_date.split(
                          "T"
                      )[0] &&
                  passportDepartmentCode.value ===
                      counterpartyRequest.value.passport.passport_code &&
                  passportRegistrationAddress.value ===
                      counterpartyRequest.value.passport.passport_address)
        );
    }
    return false;
});
const { $toast, $router } = useNuxtApp();

const isValid = computed(() => {
    if (!requestEditId && !files.value.length) {
        return false;
    }

    if (type.value === "LegalEntityAndOrganization") {
        return (
            nameIsValid.value &&
            innIsValid.value &&
            legalAddressIsValid.value &&
            actualAddressIsValid.value &&
            kppIsValid.value &&
            ogrnIsValid.value &&
            sphereIsValid.value
        );
    } else {
        return (
            nameIsValid.value &&
            innIsValid.value &&
            legalAddressIsValid.value &&
            actualAddressIsValid.value &&
            ogrnIsValid.value &&
            passportIsValid.value &&
            sphereIsValid.value
        );
    }
});
const buttonActive = computed(() => {
    if (requestEditId) {
        return (
            (!dataIsEqualLastRequest.value || requestAcceptChanged.value) &&
            isValid.value
        );
    }
    return isValid.value;
});
const sendRequest = async () => {
    if (!buttonActive.value) {
        return;
    }
    if (counterpartyRequest.value && requestEditId) {
        if (!requestAcceptChanged.value) {
            console.log(
                acceptValueToStatus(selectedAcceptType.value),
                selectedAcceptType.value
            );
            var new_request_data =
                await CounterpartiesRequestsService.updateCounterpartyRequestStatusCounterpartiesRequestsIdStatusPut(
                    counterpartyRequest.value.id,
                    acceptValueToStatus(selectedAcceptType.value)
                );
            counterpartyRequest.value = new_request_data;
        }

        if (dataIsEqualLastRequest.value) return;
    }
    const data = {
        name: name.value,
        inn: inn.value,
        legal_address: legalAddress.value,
        actual_address: actualAddress.value,
        ogrn: ogrn.value,
        counterparty_type: type.value,
        sphere_id: selectedSphere.value.value,
    };
    if (type.value === "IndividualEntrepreneur") {
        data.passport = {
            first_name: passportFirstName.value,
            last_name: passportLastName.value,
            patronymic: passportPatronymic.value || null,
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
        if (requestEditId) {
            var request =
                await CounterpartiesRequestsService.updateCounterpartyRequestStatusCounterpartiesRequestsIdPut(
                    requestEditId,
                    data
                );
            counterpartyRequest.value = request;
        } else {
            var request =
                await CounterpartiesRequestsService.createAccreditationRequestCounterpartiesRequestsPost(
                    { counterparty: data, files: files.value },
                    counterpartyId
                );
            $toast.success("Запрос успешно отправлен");
            $router.push({
                name: routesNames.lk.organizations.index,
                params: { id: counterpartyId },
            });
        }
    } catch (error) {
        console.log(error);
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
    .patronymic {
        display: flex;
        flex-direction: column;
        gap: 5px;
    }
}
.event-form-label {
    font-size: 14px;
    color: $text-color;
    text-decoration: none;
    margin-left: 3px;
}
.warning {
    font-size: 14px;
    font-weight: 500;
    text-align: center;
    color: $text-color-secondary;
    opacity: 1;
    transition: opacity 0.3s ease-in-out;

    &.hide {
        opacity: 0;
    }
}
</style>
