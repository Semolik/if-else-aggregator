<template>
    <div>
        <input type="file" ref="fileInput" />
        <div @click="sendreq">Создать заявку на аккредитацию</div>
    </div>
    <div style="margin-top: 40px">
        <div style="display: flex; flex-direction: column">
            <div>CityID</div>
            <app-input v-model="cityId" />
        </div>
        <div style="display: flex; flex-direction: column">
            <div>Counterparty ID</div>
            <app-input v-model="counterpartyId" />
        </div>
        <div style="display: flex; flex-direction: column">
            <div>Category ID</div>
            <app-input v-model="categoryId" />
        </div>
        <div style="display: flex; flex-direction: column">
            <div>Tags IDs</div>
            <app-input v-model="tags_ids" />
        </div>
        <div style="display: flex; flex-direction: column">
            <div>Preview Image</div>
            <input type="file" ref="fileInput2" />
        </div>
        <apbutton @click="createEvent" active>Create Event</apbutton>
    </div>
</template>
<script setup>
import {
    CounterpartiesService,
    CounterpartiesRequestsService,
} from "~~/client";
const fileInput = ref(null);
const fileInput2 = ref(null);
const cityId = ref("");
const counterpartyId = ref("");
const tags_ids = ref("");
const categoryId = ref("");
const sendreq = async () => {
    await CounterpartiesRequestsService.createAccreditationRequestCounterpartiesRequestsPost(
        {
            counterparty: JSON.stringify({
                actual_address: "123 Main St, Suite 400, New York, NY 10001",
                inn: "1234567890", // Valid format for Russian INN
                name: "Acme Corporation LLC",
                legal_entity_or_organization: {
                    kpp: "770701001", // Valid KPP format
                },
                legal_address: "123 Main St, Suite 400, New York, NY 10001",
                phone: "+7 (495) 123-45-67",
                ogrn: "1027700132195", // Valid OGRN format
                actual_address: "123 Main St, Suite 400, New York, NY 10001",
                legal_address: "123 Main St, Suite 400, New York, NY 10001",
                counterparty_type: "LegalEntityAndOrganization",
                email: "contact@acmecorp.com",
            }),
            files: [fileInput.value.files[0]],
        }
    );
};
const createEvent = async () => {
    console.log("City ID:", cityId.value);
    await CounterpartiesService.createEventCounterpartiesCounterpartyIdEventsPost(
        counterpartyId.value,
        {
            event: JSON.stringify({
                name: "Event Name",
                description: "Event Description",
                start_date: "2023-10-01T10:00:00Z",
                end_date: "2023-10-01T12:00:00Z",
                online: false,
                location: "123 Main St, Suite 400, New York, NY 10001",
                latitude: cityId.value ? null : 40.7128,
                longitude: cityId.value ? null : -74.006,
                city_id: cityId.value || null,
                tags_ids: tags_ids.value.split(",").map((tag) => tag.trim()),
                category_id: categoryId.value || null,
            }),
            preview_image: fileInput2.value.files[0],
        }
    );
};
</script>
