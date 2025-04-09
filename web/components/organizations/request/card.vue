<template>
    <nuxt-link class="counterparty-item" :to="to">
        <div class="item-head">
            <div class="item-name">
                {{ request.name }}
            </div>
            {{ stringDate }}
            <UBadge
                color="error"
                v-if="request.accepted === false"
                class="badge"
            >
                Отклонено
            </UBadge>
            <UBadge
                color="warning"
                v-else-if="request.accepted === null"
                class="badge"
            >
                На рассмотрении
            </UBadge>
            <UBadge
                color="success"
                v-else-if="request.accepted === true"
                class="badge"
            >
                Принято
            </UBadge>
        </div>
        <OrganizationsAllFields :request="request" />
        <UTabs
            v-if="changeStateButtons"
            color="neutral"
            :content="false"
            :items="types"
            class="w-full"
            v-model="selectedTypeValue"
            @update:modelValue="handleChangeStatus"
        />
    </nuxt-link>
</template>

<script setup>
import { ref, watch } from "vue";
import { CounterpartiesRequestsService } from "@/client";
const emit = defineEmits(["update:request"]);

const props = defineProps({
    request: {
        type: Object,
        required: true,
    },
    to: {
        type: Object,
        required: false,
    },
    changeStateButtons: {
        type: Boolean,
        default: false,
    },
});

const localRequest = ref({ ...props.request });

watch(
    () => props.request,
    (newRequest) => {
        localRequest.value = { ...newRequest };
    }
);

const date_time = new Date(localRequest.value.created_at);
const stringDate = date_time.toLocaleString("ru", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
});

const types = [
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

const selectedTypeValue = ref(
    localRequest.value.accepted === true
        ? "accepted"
        : localRequest.value.accepted === null
          ? "pending"
          : "rejected"
);

async function handleChangeStatus(newTypeValue) {
    let newAcceptedValue;
    switch (newTypeValue) {
        case "accepted":
            newAcceptedValue = true;
            break;
        case "pending":
            newAcceptedValue = null;
            break;
        case "rejected":
            newAcceptedValue = false;
            break;
        default:
            newAcceptedValue = localRequest.value.accepted;
    }
    await CounterpartiesRequestsService.updateCounterpartyRequestStatusCounterpartiesRequestsIdStatusPut(
        localRequest.value.id,
        newAcceptedValue
    );

    localRequest.value.accepted = newAcceptedValue;

    emit("update:request", { ...localRequest.value });
}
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

        gap: 10px;

        @include md(true) {
            flex-direction: column;
            .badge {
                @include flex-center;
                padding: 5px;
            }
        }
        @include md {
            align-items: center;
        }

        .item-name {
            font-weight: 600;
            color: $text-color;
        }
    }
}
</style>
