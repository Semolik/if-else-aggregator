<template>
    <nuxt-link class="event-card" :to="to">
        <div class="cover">
            <img :src="event.preview_image" />
            <div class="overlay">
                <div :class="['format-badge', { online: event.online }]">
                    {{ event.online ? "Онлайн" : "Офлайн" }}
                </div>
                <div class="users-count" v-if="isOrganizer">
                    {{ event.users_count }}
                    {{
                        usePluralize(event.users_count, [
                            "участник",
                            "участника",
                            "участников",
                        ])
                    }}
                </div>

                <div
                    class="added-users"
                    v-if="isOrganizer && event.new_users_count"
                >
                    +{{ event.new_users_count }}
                    {{
                        usePluralize(event.new_users_count, [
                            "новый участник",
                            "новых участника",
                            "новых участников",
                        ])
                    }}
                </div>
            </div>
        </div>
        <div class="event-info">
            <div class="name">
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
    </nuxt-link>
</template>
<script setup>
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
});
const dateString = computed(() => {
    const date = new Date(event.start_date);
    const now = new Date();
    const options = {
        day: "2-digit",
        month: "long",
        hour: "2-digit",
        minute: "2-digit",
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
            .users-count {
                position: absolute;
                top: 8px;
                right: 8px;
                margin-left: auto;
                font-size: 14px;
                background-color: #36f;
                height: min-content;
                color: #fff;
                padding: 2px 8px;
                border-radius: 8px;
            }

            .format-badge {
                position: absolute;
                top: 8px;
                left: 8px;
                font-size: 14px;
                background-color: hsl(101, 100%, 60%);
                color: $text-color;
                padding: 2px 8px;
                border-radius: 8px;

                &.online {
                    background-color: hsl(0, 100%, 60%);
                    color: #fff;
                }
            }
            .added-users {
                position: absolute;
                top: 38px;
                right: 8px;
                font-size: 14px;
                background-color: hsl(33, 100%, 50%);
                color: $text-color;
                padding: 2px 8px;
                border-radius: 8px;
            }
        }
        img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center;
            transition: transform 0.3s ease;
        }
        &:hover img {
            transform: scale(1.04);
        }
    }

    .event-info {
        display: flex;
        flex-direction: column;
        padding-left: 8px;

        .name {
            font-size: 16px;
            font-weight: 600;
            color: $text-color;
            text-overflow: ellipsis;
            overflow: hidden;
            white-space: nowrap;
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
    }
}
</style>
