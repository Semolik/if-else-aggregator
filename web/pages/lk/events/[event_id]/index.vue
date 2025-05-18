<template>
    <div class="event-page">
        <UBreadcrumb :items="sections" />
        <div class="head-line">
            <div class="name">{{ event.name }}</div>
        </div>
        <div class="description">
            <div class="label" v-if="event.description">Описание</div>
            <div class="value">
                {{ event.description }}
            </div>
        </div>

        <div class="event-info">
            <div class="event-info-item">
                <div class="item-name">Формат мероприятия</div>
                <div class="item-value">
                    {{ event.online ? "Онлайн" : "Офлайн" }}
                </div>
            </div>
            <div class="event-info-item">
                <div class="item-name">Теги</div>
                <div class="item-value">
                    {{ event.tags.map((tag) => tag.name).join(", ") }}
                </div>
            </div>
            <div class="event-info-item" v-if="isEndsInStartDay">
                <div class="item-name">Дата</div>
                <div class="item-value">
                    {{ dateStart }}
                    <span v-if="event.start_date !== event.end_date"> - </span>
                    {{ dateEndShort }}
                </div>
            </div>
            <template v-else>
                <div class="event-info-item">
                    <div class="item-name">Дата начала</div>
                    <div class="item-value">
                        {{ dateStart }}
                    </div>
                </div>
                <div class="event-info-item">
                    <div class="item-name">Дата конца</div>
                    <div class="item-value">
                        {{ dateEnd }}
                    </div>
                </div>
            </template>
            <div class="event-info-item" v-if="event.online">
                <div class="item-name">Город проведения</div>
                <div class="item-value">
                    {{ event.city.name }}
                </div>
            </div>
            <div class="event-info-item" v-else>
                <div class="item-name">Адрес проведения</div>
                <div class="item-value">
                    {{ event.location }}
                </div>
            </div>
            <div class="event-info-item">
                <div class="item-name">Категория</div>
                <div class="item-value">
                    {{ event.category.name }}
                </div>
            </div>
            <div class="event-info-item">
                <div class="item-name">
                    Количество участников{{
                        event.periodic ? " (на ближайшую сессию)" : ""
                    }}
                </div>
                <div class="item-value">
                    {{ event.users_count }}
                </div>
            </div>
            <div class="event-info-item">
                <div class="item-name">Количество просмотров</div>
                <div class="item-value">
                    {{ event.views_count }}
                </div>
            </div>
        </div>

        <div class="event-page-selections">
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.lk.eventId.eventIdEdit,
                    params: { event_id },
                }"
            >
                Редактировать мероприятие
            </nuxt-link>
            <nuxt-link
                class="selection-link"
                v-if="first_session_id"
                :to="{
                    name: routesNames.lk.sessionsEventSessionIdRegistrations,
                    params: { event_session_id: first_session_id },
                }"
            >
                Участники мероприятия
            </nuxt-link>
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.lk.eventId.eventIdExperts,
                    params: { event_id },
                }"
            >
                Эксперты мероприятия
            </nuxt-link>
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.lk.eventId.eventIdSessions,
                    params: { event_id },
                }"
                v-if="event.periodic"
            >
                Сессии мероприятия
            </nuxt-link>
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.lk.eventId.eventIdStats,
                    params: { event_id },
                }"
            >
                Статистика мероприятия
            </nuxt-link>
            <nuxt-link
                class="selection-link"
                :to="{
                    name: routesNames.eventsEventId,
                    params: { event_id },
                }"
            >
                Перейти на страницу мероприятия
            </nuxt-link>
        </div>
        <div class="event-images">
            <div class="image">
                <div class="name">Обложка мероприятия</div>
                <img
                    :src="event.preview_image"
                    alt="Обложка"
                    class="event-image preview"
                />
            </div>
            <div class="image" v-if="event.detail_image">
                <div class="name">Детальное изображение мероприятия</div>
                <img
                    :src="event.detail_image"
                    alt="Изображение"
                    class="event-image"
                />
            </div>
        </div>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { EventService } from "~/client";
const { event_id } = useRoute().params;
const event = await EventService.getEventFullEventsEventIdFullGet(event_id);
const sections = inject("sections");
const dateStart = computed(() => {
    const date = new Date(event.start_date);
    const now = new Date();
    const options = {
        day: "2-digit",
        month: "long",
    };
    if (!event.periodic) {
        options.hour = "2-digit";
        options.minute = "2-digit";
    }
    if (date.getFullYear() !== now.getFullYear()) {
        options.year = "numeric";
    }
    return date.toLocaleDateString("ru-RU", options).replace(" г.", "");
});
const dateEnd = computed(() => {
    const date = new Date(event.end_date);
    const now = new Date();
    const options = {
        day: "2-digit",
        month: "long",
    };
    if (!event.periodic) {
        options.hour = "2-digit";
        options.minute = "2-digit";
    }
    if (date.getFullYear() !== now.getFullYear()) {
        options.year = "numeric";
    }
    return date.toLocaleDateString("ru-RU", options).replace(" г.", "");
});
const dateEndShort = computed(() => {
    const date = new Date(event.end_date);
    return date.toLocaleTimeString("ru-RU", {
        hour: "2-digit",
        minute: "2-digit",
    });
});
const isEndsInStartDay = computed(() => {
    const startDate = new Date(event.start_date);
    const endDate = new Date(event.end_date);
    return (
        startDate.getDate() === endDate.getDate() &&
        startDate.getMonth() === endDate.getMonth() &&
        startDate.getFullYear() === endDate.getFullYear()
    );
});
const first_session_id = ref(null);
if (!event.periodic) {
    const sessions =
        await EventService.getEventSessionsEventsEventIdSessionsGet(event_id);
    if (sessions.length > 0) {
        first_session_id.value = sessions[0].id;
    }
}
</script>
<style lang="scss" scoped>
.event-page {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 10px;
    width: 100%;

    .head-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        .badge {
            height: 30px;
        }
        .name {
            font-size: 24px;
            font-weight: 600;
            color: $text-color-secondary;
            margin-bottom: 10px;
        }
    }
    .description {
        display: flex;
        flex-direction: column;
        gap: 10px;
        .label {
            font-size: 14px;
            font-weight: 500;
            font-weight: 600;
        }
        .value {
            font-size: 14px;
            font-weight: 400;
        }
    }
    .event-info {
        display: flex;
        flex-direction: column;
        gap: 10px;
        .event-info-item {
            display: flex;
            flex-direction: row;
            align-items: center;
            gap: 5px;
            .item-name {
                font-size: 14px;
                font-weight: 500;
                font-weight: 600;
                &:after {
                    content: ":";
                }
            }
            .item-value {
                font-size: 14px;

                font-weight: 400;
            }
        }
    }
    .event-page-selections {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        width: 100%;
        grid-template-rows: min-content;
        gap: 10px;

        width: 100%;
        border-radius: 20px;
        @include md(true) {
            grid-template-columns: 1fr;
        }
        .selection-link {
            padding: 20px;
            border-radius: 20px;
            border: 1px solid $border-color;
            color: $text-color;
            text-decoration: none;
            text-align: center;
            @include flex-center;

            &:hover {
                border-color: black;
            }
        }
    }
    .columns {
        display: flex;
        gap: 10px;
        justify-content: space-between;
        width: 100%;
    }
    .event-images {
        display: flex;
        gap: 10px;

        @include md(true) {
            flex-direction: column;
        }
        .image {
            display: flex;
            flex-direction: column;
            gap: 10px;

            width: 100%;

            @include sm {
                flex-direction: column;
                max-width: 300px;
            }
            .name {
                font-size: 14px;
                font-weight: 500;
                font-weight: 600;
            }
            .event-image {
                width: 100%;
                height: 100%;
                border-radius: 20px;
                border: 1px solid $border-color;
                object-fit: cover;
                aspect-ratio: 16 / 9;
            }
        }
    }
}
</style>
