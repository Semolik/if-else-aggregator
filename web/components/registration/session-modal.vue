<template>
    <UModal
        v-model:open="sessionModalOppened"
        @after:leave="CloseModal"
        :title="title"
    >
        <template #body>
            <div class="flex gap-2 flex-col">
                <template v-if="!isShowStatus">
                    <div>
                        Вы уверены что хотите записаться на мероприятие "{{
                            event.name
                        }}", которое состоится {{ date }}
                    </div>
                    <div class="flex w-full gap-2 pt-[10px]">
                        <app-button @click="submitModal" class="w-full" active
                            >Да</app-button
                        >
                        <app-button
                            @click="sessionModalOppened = false"
                            class="w-full"
                            active
                            >Нет</app-button
                        >
                    </div>
                </template>
                <template v-else>
                    <div class="flex flex-col gap-2">
                        <div class="flex flex-col">
                            <div class="text-md font-semibold">Мероприятие</div>
                            <div class="text-sm text-[#929292]">
                                {{ event.name }}
                            </div>
                        </div>
                        <div class="flex flex-col">
                            <div class="text-md font-semibold">
                                Дата и время
                            </div>
                            <div class="text-sm text-[#929292]">
                                {{ date }}
                            </div>
                        </div>
                        <div class="flex flex-col gap-1">
                            <div class="text-md font-semibold">Статус</div>
                            <UBadge
                                :color="statuses[session.status].color"
                                class="w-fit"
                            >
                                {{ statuses[session.status].text }}
                            </UBadge>
                        </div>
                        <app-button
                            active
                            red
                            @click="() => emit('cancel', session)"
                        >
                            Отменить регистрацию
                        </app-button>
                    </div>
                </template>
                <app-button
                    active
                    @click="inviteFriendModalOpened = true"
                    outline
                    v-if="!hideInviteFriend"
                >
                    Пригласить друга
                </app-button>
            </div>
        </template>
    </UModal>
    <sessions-invite-friend-modal
        v-model:open="inviteFriendModalOpened"
        :session-id="session.id"
        :event="event"
        v-if="session"
    />
</template>
<script setup>
import { EventService, EventRegistrationStatus } from "~/client";
const statuses = {
    pending: {
        color: "warning",
        text: "Ожидает подтверждения",
    },
    accepted: {
        color: "success",
        text: "Подтверждено",
    },
    rejected: {
        color: "error",
        text: "Отклонено",
    },
};

const sessionModalOppened = ref(false);
const inviteFriendModalOpened = ref(false);
const props = defineProps({
    session: { type: Object },
    event: { type: Object },
    hideInviteFriend: { type: Boolean, default: false },
});
const isShowStatus = computed(() => {
    if (!props.session) {
        return false;
    }
    return props.session.status !== null;
});
const title = computed(() => {
    if (!props.session) {
        return "";
    }
    if (props.session.status !== null) {
        return "Cостояние регистрации";
    }
    return "Регистрация на мероприятие";
});
const emit = defineEmits([
    "update:session",
    "submit",
    "cancel",
    "invite-friend",
]);
const CloseModal = () => {
    emit("update:session", null);
};
watch(
    () => props.session,
    (value) => {
        if (value) {
            sessionModalOppened.value = true;
        } else {
            sessionModalOppened.value = false;
        }
    }
);
const date = computed(() => {
    if (!props.session) {
        return "";
    }

    const startDate = new Date(props.session.start_date);

    // Форматируем дату как "19 мая"
    const dateFormatter = new Intl.DateTimeFormat("ru-RU", {
        day: "2-digit",
        month: "long",
    });

    // Форматируем время как "21:18"
    const timeFormatter = new Intl.DateTimeFormat("ru-RU", {
        hour: "2-digit",
        minute: "2-digit",
    });

    const formattedDate = dateFormatter.format(startDate);
    const formattedTime = timeFormatter.format(startDate);

    return `${formattedDate} в ${formattedTime}`;
});
const submitModal = () => {
    emit("submit", {
        ...props.session,
        status: EventRegistrationStatus.PENDING,
    });
    sessionModalOppened.value = false;
};
</script>
<style lang="scss" scoped></style>
