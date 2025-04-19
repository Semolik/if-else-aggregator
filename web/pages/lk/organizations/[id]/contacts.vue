<template>
    <app-form full-height headline="Контакты организации" max-width="600px">
        <template #top>
            <UBreadcrumb :items="sections" />
        </template>
        <div class="text-center text-md text-gray-500">
            {{ name }}
        </div>
        <app-input
            v-model="description"
            label="Описание"
            type="textarea"
            white
            rows="3"
        />
        <div class="flex gap-2 flex-col md:flex-row">
            <app-input v-model="vk" label="ВКонтакте" type="text" white />
            <app-input v-model="ok" label="Одноклассники" type="text" white />
        </div>

        <div class="flex gap-2 flex-col md:flex-row">
            <app-input v-model="whatsapp" label="WhatsApp" type="text" white />
            <app-input v-model="telegram" label="Telegram" type="text" white />
        </div>
        <div class="flex gap-2 flex-col md:flex-row">
            <app-input v-model="website" label="Сайт" type="text" white />
            <app-input v-model="phone" label="Телефон" type="text" white />
        </div>
        <app-input v-model="email" label="Email" type="text" white />

        <app-button :active="buttonActive" @click="updateContacts">
            Сохранить
        </app-button>
    </app-form>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { CounterpartiesService } from "@/client";
import { UBreadcrumb } from "#components";
const { id } = useRoute().params;
const sections = [
    ...inject("sections"),
    {
        label: "Контакты",
        to: { name: routesNames.lk.organizations.id.contacts, params: { id } },
    },
];

const counterparty = ref(
    await CounterpartiesService.getCounterpartyFullInfoCounterpartiesIdFullInfoGet(
        id
    )
);
const name = counterparty.value.last_accepted_request
    ? counterparty.value.last_accepted_request.name
    : counterparty.value.last_request.name;
const vk = ref(counterparty.value.contacts.vk);
const telegram = ref(counterparty.value.contacts.telegram);
const email = ref(counterparty.value.contacts.email);
const ok = ref(counterparty.value.contacts.ok);
const website = ref(counterparty.value.contacts.website);
const whatsapp = ref(counterparty.value.contacts.whatsapp);
const phone = ref(counterparty.value.contacts.phone);
const description = ref(counterparty.value.contacts.description);
const buttonActive = computed(() => {
    return (
        vk.value !== counterparty.value.contacts.vk ||
        telegram.value !== counterparty.value.contacts.telegram ||
        email.value !== counterparty.value.contacts.email ||
        ok.value !== counterparty.value.contacts.ok ||
        website.value !== counterparty.value.contacts.website ||
        whatsapp.value !== counterparty.value.contacts.whatsapp ||
        phone.value !== counterparty.value.contacts.phone ||
        description.value !== counterparty.value.contacts.description
    );
});
const updateContacts = async () => {
    if (!buttonActive.value) {
        return;
    }
    counterparty.value.contacts =
        await CounterpartiesService.updateCounterpartyContactsCounterpartiesCounterpartyIdContactsPut(
            id,
            {
                vk: vk.value,
                telegram: telegram.value,
                email: email.value,
                ok: ok.value,
                website: website.value,
                whatsapp: whatsapp.value,
                phone: phone.value,
                description: description.value,
            }
        );
};
</script>
