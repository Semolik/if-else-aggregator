<template>
    <UModal v-model:open="open" title="Отменить регистрацию">
        <template #body>
            <div class="">
                Вы уверены что хотите отменить регистрацию на мероприятие "{{
                    event.name
                }}" {{ getDate(session.start_date) }} в
                {{ getTime(session.start_date) }}?
            </div>
            <div class="flex w-full gap-2 pt-[10px]">
                <app-button
                    red
                    @click="deleteSessionRegistrations"
                    class="w-full"
                    active
                >
                    Да
                </app-button>
                <app-button @click="open = false" class="w-full" active
                    >Нет</app-button
                >
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { EventsSessionsService } from "~/client";
const props = defineProps({
    session: {
        type: Object,
        required: true,
    },
    event: {
        type: Object,
        required: true,
    },
    open: {
        type: Boolean,
        default: false,
    },
});
const emit = defineEmits(["deleted", "update:open"]);
const deleteEventRegistrationModalOpened = ref(false);
const open = computed({
    get: () => props.open,
    set: (value) => {
        emit("update:open", value);
    },
});
const deleteSessionRegistrations = async () => {
    await EventsSessionsService.unregisterFromEventSessionEventsSessionsSessionIdRegistrationsDelete(
        props.session.id
    );
    open.value = false;
    emit("deleted");
};
</script>
