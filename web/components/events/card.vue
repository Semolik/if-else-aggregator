<template>
    <component class="event-card" :to="to" :is="coverAsLink ? 'div' : NuxtLink">
        <slot name="top" />
        <component class="cover" :to="to" :is="coverAsLink ? NuxtLink : 'div'">
            <img :src="event.preview_image" />
            <div class="overlay">
                <div :class="['format-badge', { online: event.online }]">
                    {{ event.online ? "Онлайн" : "Офлайн" }}
                </div>
                <div
                    class="rating"
                    :class="[
                        { good: event.rating > 4 },
                        { bad: event.rating < 2.5 },
                        { neutral: event.rating >= 2.5 && event.rating <= 4 },
                        { 'not-rated': event.rating === 0 },
                    ]"
                >
                    <Icon name="material-symbols:star" />
                    <span>
                        {{ event.rating }}
                    </span>
                </div>

                <div class="views-count" v-if="event.views_count">
                    <Icon name="material-symbols:visibility" size="16" />
                    <div class="count">
                        {{ event.views_count }}
                    </div>
                </div>
                <template v-if="!isOrganizer">
                    <div
                        :class="['favorite', { active: is_favorite }]"
                        @click.stop.prevent="toggleFavorite"
                    >
                        <div class="incons-wrapper">
                            <Icon
                                name="material-symbols:favorite"
                                class="active"
                            />
                            <Icon
                                name="material-symbols:favorite-outline"
                                class="inactive"
                            />
                        </div>
                    </div>
                </template>
            </div>
        </component>
        <div
            class="event-info"
            :data-has-marking="event.use_marking ? 'true' : null"
        >
            <div class="name">
                <div v-if="event.use_marking" class="is-marking"></div>
                {{ event.name }}
            </div>
            <div class="line">
                <div class="date">
                    {{ dateString }}
                </div>

                <div class="tags">
                    {{ tagsString }}
                </div>
            </div>
        </div>
        <slot name="bottom" />
    </component>
</template>
<script setup>
import { NuxtLink } from "#components";
import { EventService } from "~/client";
import { useAuthStore } from "~/stores/auth";
import { useAppStateStore } from "~/stores/app-state";
const authStore = useAuthStore();
const appStateStore = useAppStateStore();
const { event, isOrganizer } = defineProps({
    event: {
        type: Object,
        required: true,
    },
    isOrganizer: {
        type: Boolean,
        default: false,
    },
    to: {
        type: [Object, String],
        default: null,
    },
    coverAsLink: {
        type: Boolean,
        default: false,
    },
});
const is_favorite = ref(event.interested_status.interested);
const toggleFavorite = async () => {
    if (!authStore.logined) {
        appStateStore.openLoginModal();
        return;
    }
    is_favorite.value = !is_favorite.value;
    try {
        await EventService.setInterestedStatusEventsEventIdInterestedPut(
            event.id,
            is_favorite.value
        );
    } catch (e) {
        is_favorite.value = !is_favorite.value;
    }
};
const dateString = computed(() => {
    const date = new Date(event.start_date);
    const now = new Date();
    const options = {
        day: "2-digit",
        month: "long",
        hour: event.periodic ? undefined : "2-digit",
        minute: event.periodic ? undefined : "2-digit",
    };
    if (date.getFullYear() !== now.getFullYear()) {
        options.year = "numeric";
    }
    return date.toLocaleDateString("ru-RU", options).replace(" г.", "");
});
const tagsString = computed(() => {
    return event.tags.map((tag) => tag.name).join(", ");
});
</script>
<style scoped lang="scss">
.event-card {
    display: flex;
    flex-direction: column;
    gap: 8px;
    cursor: pointer;

    .cover {
        width: 100%;
        aspect-ratio: 16 / 9;
        overflow: hidden;
        border-radius: 16px;
        position: relative;

        .overlay {
            position: absolute;
            inset: 0;
            background: linear-gradient(
                0deg,
                rgba(0, 0, 0, 0.5) 0%,
                rgba(0, 0, 0, 0.2) 30%,
                rgba(0, 0, 0, 0.2) 100%
            );

            .users-count {
                position: absolute;
                top: 10px;
                right: 10px;
                margin-left: auto;
                font-size: 14px;
                background-color: #36f;
                height: min-content;
                color: #fff;
                padding: 2px 10px;
                border-radius: 8px;
            }

            .rating {
                position: absolute;
                bottom: 10px;
                right: 10px;
                width: 50px;
                height: 20px;
                border-radius: 8px;

                display: flex;
                justify-content: center;
                align-items: center;
                color: $text-color;
                font-size: 14px;

                &.good {
                    background-color: hsl(101, 100%, 60%);
                }

                &.bad {
                    background-color: hsl(0, 100%, 60%);
                }

                &.neutral {
                    background-color: $accent-warning;
                }

                &.not-rated {
                    background-color: white;
                    color: $text-color;
                }
            }

            .format-badge {
                position: absolute;
                top: 10px;
                left: 10px;
                font-size: 14px;
                background-color: hsl(101, 100%, 60%);
                color: $text-color;
                padding: 2px 10px;
                border-radius: 8px;

                &.online {
                    background-color: hsl(0, 100%, 60%);
                    color: #fff;
                }
            }

            .favorite {
                position: absolute;
                top: 10px;
                right: 10px;
                width: 30px;
                height: 30px;
                border-radius: 8px;

                display: flex;
                justify-content: center;
                align-items: center;
                cursor: pointer;

                &.active .incons-wrapper {
                    .active {
                        opacity: 1;
                    }

                    .inactive {
                        opacity: 0;
                    }
                }

                &:not(.active) .incons-wrapper {
                    .active {
                        opacity: 0;
                    }

                    .inactive {
                        opacity: 1;
                    }
                }

                .incons-wrapper {
                    width: 100%;
                    height: 100%;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    position: relative;

                    .inactive,
                    .active {
                        position: absolute;
                        top: 0;
                        left: 0;
                        width: 100%;
                        height: 100%;
                        color: white;
                        opacity: 0;
                    }
                }
            }

            .views-count {
                position: absolute;
                display: flex;
                align-items: center;
                bottom: 10px;
                left: 10px;
                font-size: 12px;
                height: min-content;
                gap: 5px;
                color: #fff;
            }
        }

        img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center;
            transition: transform 0.3s ease;
        }
    }

    .cover:hover img {
        transform: scale(1.04);
    }

    .event-info {
        display: flex;
        flex-direction: column;
        padding-left: 8px;

        .name {
            position: relative;
            font-size: 16px;
            font-weight: 600;
            color: $text-color;
            text-overflow: ellipsis;
            overflow: hidden;
            white-space: nowrap;
            &:has(.is-marking) {
                padding-left: 15px;
            }
        }

        .line {
            display: flex;
            gap: 10px;
            align-items: center;
            font-size: 14px;
            font-weight: 400;
            color: $text-color-tertiary;
            text-overflow: ellipsis;
            overflow: hidden;
            white-space: nowrap;

            .date {
                font-size: 14px;
                font-weight: 400;
                color: $text-color-tertiary;
                text-overflow: ellipsis;
            }

            .tags {
                color: $text-color-secondary;
                font-weight: 600;
                text-overflow: ellipsis;
                overflow: hidden;
                white-space: nowrap;
            }
        }

        .is-marking {
            position: absolute;
            left: 4px;
            top: 7px;
            width: 8px;
            height: 8px;
            border-radius: 50%;

            animation: pulse 1s infinite;
        }
    }

    .event-info[data-has-marking] .name {
        padding-left: 15px;
    }

    @keyframes pulse {
        0% {
            transform: scale(0.7);
            background-color: #00ffcc;
            opacity: 0.4;
        }

        50% {
            transform: scale(1);
            background: black;
            opacity: 1;
        }

        100% {
            transform: scale(0.7);
            background-color: #00ffcc;
            opacity: 0.4;
        }
    }
}
</style>
