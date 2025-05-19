<template>
    <UModal
        v-model:open="rejectPendingRegistrationsModalOpened"
        title="Отклонить не рассмотренные заявки?"
    >
        <template #body>
            <div class="grid gap-4 grid-cols-2">
                <app-button
                    red
                    active
                    @click="
                        () => {
                            rejectPendingRegistrations = true;
                            rejectPendingRegistrationsModalOpened = false;
                            sendForm();
                        }
                    "
                >
                    Да
                </app-button>
                <app-button active @click="rejectPendingRegistrations = false">
                    Нет
                </app-button>
            </div>
        </template>
    </UModal>
    <app-form
        fullHeight
        :headline="session_id ? 'Редактирование сессии' : 'Создание сессии'"
    >
        <template #top>
            <UBreadcrumb :items="sections" />
        </template>

        <div class="flex flex-col gap-1">
            <div class="flex flex-col gap-1" v-if="session_id">
                <div class="text-sm text-center">Регистрация</div>
                <UTabs
                    color="neutral"
                    :content="false"
                    :items="[{ label: 'Открыта' }, { label: 'Закрыта' }]"
                    :model-value="registrationClosed ? '1' : '0'"
                    @update:model-value="
                        (value) => (registrationClosed = value === '1')
                    "
                />
            </div>

            <app-input
                type="date"
                white
                label="Дата"
                v-model="date"
                :min="minDate"
                :max="maxDate"
            />
            <app-input
                type="time"
                white
                label="Время начала"
                v-model="timeStart"
            />
            {{ timeStart }}
            <app-input
                type="time"
                white
                label="Время окончания"
                v-model="timeEnd"
            />

            <app-button
                active
                class="mt-2"
                :to="{
                    name: routesNames.lk.sessionsEventSessionIdRegistrations,
                    params: { event_session_id: session_id },
                }"
                v-if="session_id"
            >
                Участники сессии
            </app-button>
            <app-button :active="buttonActive" @click="sendForm">
                {{ session_id ? "Сохранить" : "Создать" }}
            </app-button>

            <app-button
                red
                active
                v-if="session_id"
                @click="deleteModalOpen = true"
            >
                Удалить
            </app-button>
        </div>
    </app-form>
    <UModal v-model:open="deleteModalOpen" title="Удалить сессию">
        <template #body>
            <div class="flex flex-col gap-2">
                <div class="text-md mb-2">
                    Вы уверены, что хотите удалить сессию?
                </div>
                <div class="flex gap-2">
                    <app-button
                        red
                        active
                        @click="deleteSession"
                        class="w-full"
                    >
                        Да
                    </app-button>
                    <app-button
                        active
                        @click="deleteModalOpen = false"
                        class="w-full"
                    >
                        Нет
                    </app-button>
                </div>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { EventService, EventsSessionsService } from "~/client";

const { event_id, session_id } = defineProps({
    event_id: {
        type: String,
        required: false,
    },
    session_id: {
        type: String,
        required: false,
    },
});
const session = ref(null);
const deleteModalOpen = ref(false);
if (session_id) {
    session.value =
        await EventsSessionsService.getEventSessionEventsSessionsSessionIdGet(
            session_id
        );
}
const event = await EventService.getEventEventsEventIdGet(
    session.value ? session.value.event_id : event_id
);
const registrationClosed = ref(
    session.value ? session.value.registration_closed : false
);
const sections = computed(() => [
    {
        label: event.counterparty.last_accepted_request.name,
        to: {
            name: routesNames.lk.organizations.id.index,
            params: { id: event.counterparty.id },
        },
    },
    {
        label: "Мероприятия",
        to: {
            name: routesNames.lk.events,
            query: {
                counterpartyId: event.counterparty.id,
            },
        },
    },
    {
        label: event.name,
        to: {
            name: routesNames.lk.eventId.index,
            params: { event_id: event.id },
        },
    },
    {
        label: "Сессии",
        to: {
            name: routesNames.lk.eventId.eventIdSessions,
            params: { event_id: event.id },
        },
    },
    ...(session.value
        ? [
              {
                  label: `Сессия ${new Date(
                      session.value.start_date
                  ).toLocaleTimeString([], {
                      year: "numeric",
                      month: "2-digit",
                      day: "2-digit",
                      hour: "2-digit",
                      minute: "2-digit",
                  })}`,
                  to: {
                      name: routesNames.lk.sessionsEventSessionId,
                      params: { event_session_id: session.value.id },
                  },
              },
          ]
        : [{ label: "Создать" }]),
]);

const minDate = event.start_date.split("T")[0];
const maxDate = event.end_date.split("T")[0];

const { $toast } = useNuxtApp();

const date = ref(
    session.value ? session.value.start_date.split("T")[0] : minDate
);
const timeStart = ref(
    session.value ? session.value.start_date.split("T")[1] : "12:00"
);
const timeEnd = ref(
    session.value ? session.value.end_date.split("T")[1] : "13:00"
);
const buttonActive = computed(
    () =>
        !!(date.value && timeStart.value && timeEnd.value) &&
        (session.value
            ? timeStart.value !==
                  session.value.start_date.split("T")[1].split(".")[0] ||
              timeEnd.value !==
                  session.value.end_date.split("T")[1].split(".")[0] ||
              date.value !== session.value.start_date.split("T")[0] ||
              registrationClosed.value !== session.value.registration_closed
            : true)
);

watch(
    [date, timeStart, timeEnd],
    (
        [date, timeStartValue, timeEndValue],
        [prevDate, prevTimeStart, prevTimeEnd]
    ) => {
        const start = new Date(`${date}T${timeStartValue}`);
        const end = new Date(`${date}T${timeEndValue}`);

        const timeStartChanged = timeStartValue !== prevTimeStart;
        const timeEndChanged = timeEndValue !== prevTimeEnd;
        const dateChanged = date !== prevDate;

        if (start >= end) {
            if (timeEndChanged) {
                const newStart = new Date(end);
                newStart.setHours(newStart.getHours() - 1);
                timeStart.value = `${newStart.getHours().toString().padStart(2, "0")}:${newStart.getMinutes().toString().padStart(2, "0")}`;
            } else if (timeStartChanged) {
                const newEnd = new Date(start);
                newEnd.setHours(newEnd.getHours() + 1);
                timeEnd.value = `${newEnd.getHours().toString().padStart(2, "0")}:${newEnd.getMinutes().toString().padStart(2, "0")}`;
            } else if (dateChanged) {
                const newEnd = new Date(start);
                newEnd.setHours(newEnd.getHours() + 1);
                timeEnd.value = `${newEnd.getHours().toString().padStart(2, "0")}:${newEnd.getMinutes().toString().padStart(2, "0")}`;
            }
        }
    },
    { deep: true }
);
watch(
    [date, timeStart, timeEnd],
    (
        [date, timeStartValue, timeEndValue],
        [prevDate, prevTimeStart, prevTimeEnd]
    ) => {
        const start = new Date(`${date}T${timeStartValue}`);
        const end = new Date(`${date}T${timeEndValue}`);

        // Определяем, какое поле было изменено
        const timeStartChanged = timeStartValue !== prevTimeStart;
        const timeEndChanged = timeEndValue !== prevTimeEnd;
        const dateChanged = date !== prevDate;

        if (start >= end) {
            // Если изменили время окончания и оно стало раньше начала
            if (timeEndChanged) {
                const newStart = new Date(end);
                newStart.setHours(newStart.getHours() - 1);
                timeStart.value = `${newStart.getHours().toString().padStart(2, "0")}:${newStart.getMinutes().toString().padStart(2, "0")}`;
            }
            // Если изменили время начала и оно стало позже окончания
            else if (timeStartChanged) {
                const newEnd = new Date(start);
                newEnd.setHours(newEnd.getHours() + 1);
                timeEnd.value = `${newEnd.getHours().toString().padStart(2, "0")}:${newEnd.getMinutes().toString().padStart(2, "0")}`;
            }
            // Если изменили дату (но время осталось тем же)
            else if (dateChanged) {
                // Просто добавляем 1 час к времени окончания
                const newEnd = new Date(start);
                newEnd.setHours(newEnd.getHours() + 1);
                timeEnd.value = `${newEnd.getHours().toString().padStart(2, "0")}:${newEnd.getMinutes().toString().padStart(2, "0")}`;
            }
        }
    },
    { deep: true }
);
const rejectPendingRegistrationsModalOpened = ref(false);
const rejectPendingRegistrations = ref(null);
const sendForm = async () => {
    if (!buttonActive.value) {
        return;
    }
    if (
        session.value &&
        !session.value.registration_closed &&
        session.value.registration_closed !== registrationClosed.value &&
        rejectPendingRegistrations.value == null
    ) {
        rejectPendingRegistrationsModalOpened.value = true;
        return;
    }
    if (rejectPendingRegistrations.value !== null) {
        if (rejectPendingRegistrations.value) {
            await EventsSessionsService.rejectPendingEventSessionRegistrationEventsSessionsSessionIdRegistrationsRejectPendingPost(
                session.value.id
            );
        }
        rejectPendingRegistrations.value = null;
    }
    const sessionData = {
        start_date: `${date.value}T${timeStart.value}`,
        end_date: `${date.value}T${timeEnd.value}`,
    };
    console.log(sessionData);
    try {
        if (session_id) {
            session.value =
                await EventsSessionsService.updateEventSessionEventsSessionsSessionIdPut(
                    session_id,
                    {
                        ...sessionData,
                        registration_closed: registrationClosed.value,
                    }
                );
            timeEnd.value = session.value.end_date.split("T")[1].split(".")[0];
            timeStart.value = session.value.start_date
                .split("T")[1]
                .split(".")[0];
        } else {
            session.value =
                await EventService.createEventSessionEventsEventIdSessionsPost(
                    event_id,
                    sessionData
                );
            $toast.success("Сессия успешно создана");
            const router = useRouter();
            router.push({
                name: routesNames.lk.sessionsEventSessionId,
                params: { event_session_id: session.value.id },
            });
        }
    } catch (error) {
        $toast.error(HandleOpenApiError(error).message);
    }
};
const deleteSession = async () => {
    try {
        await EventsSessionsService.deleteEventSessionEventsSessionsSessionIdDelete(
            session_id
        );
        $toast.success("Сессия успешно удалена");
        const router = useRouter();
        router.push({
            name: routesNames.lk.eventId.eventIdSessions,
            params: {
                event_id: event.id,
            },
        });
    } catch (error) {
        $toast.error(HandleOpenApiError(error).message);
    }
};
</script>
