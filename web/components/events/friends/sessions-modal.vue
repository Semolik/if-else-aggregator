<template>
    <UModal v-model:open="open" title="Друзья идущие на событие">
        <template #body>
            <div class="flex flex-col gap-2">
                <div
                    class="flex flex-col gap-2"
                    v-for="(day, date) in sessionsByDay"
                >
                    <div class="font-bold">
                        {{ date }} {{ day.is_passed ? " (прошедшая)" : "" }}
                    </div>
                    <div class="flex flex-col gap-2">
                        <slot name="sessions-top" />
                        <events-friends-item
                            v-for="session in day"
                            :key="session.id"
                            :session="session"
                            @click="
                                () => {
                                    selectedSession = session;
                                    selectedSessionModalOpened = true;
                                }
                            "
                        />
                    </div>
                </div>
            </div>
        </template>
    </UModal>
    <events-friends-session-modal
        v-model:open="selectedSessionModalOpened"
        :session="selectedSession"
        :event="event"
        v-if="selectedSession"
    />
</template>
<script setup>
const props = defineProps({
    sessions: {
        type: Array,
        required: true,
    },
    open: {
        type: Boolean,
        default: false,
    },
    event: {
        type: Object,
        required: true,
    },
});
const selectedSession = ref(null);
const selectedSessionModalOpened = ref(false);

const now = new Date();
const sessionsByDay = computed(() => {
    let days = {};
    let groupedSessions = groupEventSessions(props.sessions);
    Object.keys(groupedSessions).forEach((date) => {
        let sessions = groupedSessions[date];
        days[date] = sessions;
        let first_session_date = new Date(sessions[0].start_date);
        first_session_date.setHours(0, 0, 0, 0);

        days[date]["is_passed"] = first_session_date < now;
    });
    return days;
});

const emit = defineEmits(["update:open"]);
const open = computed({
    get: () => props.open,
    set: (value) => emit("update:open", value),
});
</script>
