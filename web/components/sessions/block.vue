<template>
    <div class="sessions-block">
        <div class="flex sm:justify-between items-center flex-row gap-2">
            <div class="title">
                {{
                    event.is_passed
                        ? "Даты проведения мероприятия"
                        : "Выберите дату и время"
                }}
            </div>
            <div
                class="flex gap-2 items-center"
                v-if="!event.is_passed && event.has_passed_sessions"
            >
                <div class="text-sm hidden sm:block">Показать прошедшие</div>
                <Icon
                    name="material-symbols:calendar-clock"
                    size="25"
                    class="block sm:!hidden"
                />
                <USwitch
                    :checked="event.is_passed"
                    color="neutral"
                    v-model="showPassed"
                />
            </div>
        </div>
        <div class="days" v-auto-animate>
            <div class="day" v-for="(day, dayKey) in sessionsByDay">
                <div class="text-xs text-[#929292]">
                    {{ day.timeUntilNext }}
                </div>
                <div class="day-header text-sm text-black">
                    {{ dayKey }}
                </div>
                <div class="sessions">
                    <div
                        v-click-logined="
                            () => {
                                if (session.is_passed) {
                                    return;
                                }
                                showSessionModal(session.id);
                            }
                        "
                        :key="session.id"
                        :class="[
                            'session',
                            session.is_passed ? '' : session.status,
                            { disabled: session.is_passed },
                        ]"
                        v-for="session in day.sessions"
                    >
                        {{ getTime(session.start_date) }}
                    </div>
                </div>
            </div>
        </div>
    </div>
    <RegistrationSessionModal
        @submit="(session) => emit('submit', session)"
        v-model:session="selectedSession"
        :event="event"
        @cancel="
            (session) => {
                canceledSession = session;
                cancelDialogOpen = true;
            }
        "
    />
    <RegistrationCancelModal
        :session="canceledSession"
        :event="event"
        v-model:open="cancelDialogOpen"
        v-if="canceledSession"
        @deleted="
            () => {
                emit('submit', { ...canceledSession, status: null });
                canceledSession = null;
                cancelDialogOpen = false;
                selectedSession = null;
            }
        "
    />
</template>
<script setup>
const selectedSession = ref(null);
const emit = defineEmits(["submit", "update:showPassed"]);
const props = defineProps({
    sessions: {
        type: Array,
        required: true,
    },
    event: {
        type: Object,
        required: true,
    },
    showPassed: {
        type: Boolean,
        default: false,
    },
});
const showPassed = computed({
    get: () => props.showPassed,
    set: (value) => emit("update:showPassed", value),
});
const sessionsByDay = computed(() => groupSessions(props.sessions));
const canceledSession = ref(null);
const cancelDialogOpen = ref(false);
function groupSessions(sessions) {
    const now = new Date(); // текущее время для расчёта
    const grouped = {};

    sessions.forEach((session) => {
        const startDate = new Date(session.start_date);
        const day = startDate.toLocaleDateString("ru-RU", {
            day: "2-digit",
            month: "long",
        });

        if (!grouped[day]) {
            grouped[day] = {
                sessions: [],
                timeUntilNext: calculateTimeDifference(now, startDate),
            };
        }

        grouped[day].sessions.push(session);

        if (startDate < new Date(grouped[day].sessions[0].start_date)) {
            grouped[day].timeUntilNext = calculateTimeDifference(
                now,
                startDate
            );
        }
    });

    return grouped;
}
const showSessionModal = (session_id) => {
    selectedSession.value = props.sessions.find((s) => s.id === session_id);
};

function calculateTimeDifference(currentDate, targetDate) {
    const diffMs = targetDate - currentDate;
    const absDiffMs = Math.abs(diffMs);
    const diffSecs = Math.floor(absDiffMs / 1000);
    const diffMins = Math.floor(diffSecs / 60);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);
    const diffWeeks = Math.floor(diffDays / 7);
    const diffMonths = Math.floor(diffDays / 30);
    const diffYears = Math.floor(diffMonths / 12);

    const isPast = diffMs < 0;

    if (absDiffMs < 60 * 1000) {
        return isPast ? "Только что прошло" : "Сейчас";
    } else if (diffHours < 24) {
        return isPast ? `${diffHours} ч назад` : `Через ${diffHours} ч`;
    } else if (diffDays === 1) {
        return isPast ? "Вчера" : "Завтра";
    } else if (diffDays < 7) {
        return isPast ? `${diffDays} дней назад` : `Через ${diffDays} дней`;
    } else if (diffWeeks === 1) {
        return isPast ? "Неделю назад" : "Через неделю";
    } else if (diffWeeks < 4) {
        return isPast
            ? `${diffWeeks} недели назад`
            : `Через ${diffWeeks} недели`;
    } else if (diffMonths === 1) {
        return isPast ? "Месяц назад" : "Через месяц";
    } else if (diffMonths < 12) {
        return isPast
            ? `${diffMonths} месяца назад`
            : `Через ${diffMonths} месяца`;
    } else {
        return isPast ? `${diffYears} лет назад` : `Через ${diffYears} лет`;
    }
}
</script>
<style lang="scss" scoped>
.sessions-block {
    display: flex;
    flex-direction: column;
    gap: 20px;
    .title {
        font-size: 20px;
        font-weight: bold;
        margin-right: auto;
        color: $text-color;
        @include md(true) {
            font-size: 24px;
            line-height: 28px;
        }
        @include sm(true) {
            font-size: 18px;
            line-height: 24px;
        }
    }

    .days {
        display: flex;
        flex-direction: column;
        gap: 10px;

        .day {
            display: flex;
            flex-direction: column;
            gap: 5px;
            .hr::after {
                display: flex;
                margin-top: 10px;
                flex-direction: column;
                width: 100%;
                height: 1px;
                content: "";
                display: block;
                background: #00000012;
            }

            .sessions {
                display: flex;
                flex-wrap: wrap;
                gap: 10px;

                .session {
                    padding: 5px 10px;
                    border-radius: 5px;
                    cursor: pointer;
                    letter-spacing: 3px;
                    background-color: rgb(235, 235, 235);
                    color: #36f;
                    user-select: none;

                    &.disabled {
                        background: #00000012;
                        color: #929292;
                        cursor: default;
                    }

                    &:hover {
                        background: $quinary-bg;
                    }
                    &.accepted {
                        background: #d4f8e8;
                        color: black;
                    }

                    &.rejected {
                        background: #f8d4d4;
                        color: black;
                    }

                    &.pending {
                        background: #f8f4d4;
                        color: black;
                    }
                }
            }
        }
    }
}
</style>
