<template>
    <div @click="sendreq">asdasda</div>
    <input type="file" ref="fileInput" />
</template>
<script setup>
import { CounterpartiesService } from "~~/client";
const fileInput = ref(null);
const sendreq = async () => {
    await CounterpartiesService.createAccreditationRequestCounterpartiesRequestsPost(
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
                address: "123 Main St, Suite 400, New York, NY 10001",
                counterparty_type: "LegalEntityAndOrganization",
                email: "contact@acmecorp.com",
            }),
            files: [fileInput.value.files[0]],
        }
    );
};
</script>
