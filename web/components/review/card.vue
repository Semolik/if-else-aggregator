<template>
    <div class="comment-block">
        <div class="user-info">
            <nuxt-link
                :to="{
                    name: routesNames.usersId,
                    params: { id: comment.user.id },
                }"
            >
                <UAvatar
                    :src="comment.user.image"
                    size="3xl"
                    :alt="comment.user.name"
            /></nuxt-link>
            <div class="block w-full">
                <div class="flex flex-col">
                    <nuxt-link
                        class="user-name"
                        :to="{
                            name: routesNames.usersId,
                            params: { id: comment.user.id },
                        }"
                    >
                        {{ comment.user.name }}
                    </nuxt-link>
                    <div class="stars">
                        <div
                            :class="[
                                'star',
                                { active: index <= comment.rating },
                            ]"
                            v-for="index in 5"
                        >
                            <Icon
                                :name="
                                    index <= comment.rating
                                        ? 'material-symbols:star'
                                        : 'material-symbols:star-outline'
                                "
                                class="star-icon"
                            />
                        </div>
                    </div>
                </div>
                <div class="actions" v-if="edit || deleteButton">
                    <div
                        @click="editModalOpened = true"
                        class="action"
                        v-if="edit"
                    >
                        <Icon name="material-symbols:edit" />
                        <span class="text">Редактировать</span>
                    </div>
                    <div
                        class="action"
                        @click="deleteModalOpened = true"
                        v-if="edit || deleteButton"
                    >
                        <Icon name="material-symbols:delete" />
                        <span class="text">Удалить</span>
                    </div>
                </div>
            </div>
        </div>
        <div class="review">
            {{ comment.text }}
        </div>
        <review-edit-modal
            v-model:open="editModalOpened"
            v-model:userReview="comment"
        />
        <UModal v-model:open="deleteModalOpened" title="Удалить отзыв">
            <template #body>
                <div class="flex gap-1 w-full">
                    <app-button active red @click="handleDelete" class="w-full">
                        Удалить
                    </app-button>
                    <app-button
                        active
                        @click="deleteModalOpened = false"
                        class="w-full"
                    >
                        Отмена
                    </app-button>
                </div>
            </template>
        </UModal>
    </div>
</template>
<script setup>
import { EventsReviewsService } from "~/client";
import { routesNames } from "@typed-router";
const props = defineProps({
    comment: {
        type: Object,
        required: true,
    },
    edit: {
        type: Boolean,
    },
    deleteButton: {
        type: Boolean,
    },
});
const deleteModalOpened = ref(false);
const emit = defineEmits(["update:comment", "delete"]);
const comment = computed({
    get: () => props.comment,
    set: (value) => {
        emit("update:comment", value);
    },
});
const handleDelete = async () => {
    deleteModalOpened.value = false;
    await EventsReviewsService.deleteEventReviewEventsReviewsReviewIdDelete(
        comment.value.id
    );
    emit("delete");
};
const editModalOpened = ref(false);
</script>
<style scoped lang="scss">
.comment-block {
    .user-info {
        display: flex;
        margin-top: 20px;
        flex-direction: row;
        font-weight: bolder;
        gap: 10px;

        .block {
            display: flex;

            .user-name {
                font-weight: 600;
                font-size: 16px;
                line-height: 24px;
                max-width: 80vw;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;

                &:hover {
                    text-decoration: underline;
                }

                @include lg {
                    max-width: 650px;
                }
            }

            .stars {
                display: flex;
                flex-direction: row;

                .star {
                    position: relative;
                    width: 20px;
                    height: 20px;
                }
            }
        }

        img {
            width: 55px;
            height: 55px;
            aspect-ratio: 1;
            border-radius: 50%;
        }
    }
    .actions {
        margin-left: auto;
        display: flex;
        gap: 10px;
        height: min-content;

        .action {
            display: flex;
            gap: 5px;
            cursor: pointer;
            font-size: 14px;
            background: $tertiary-bg;

            padding: 5px 10px;
            align-items: center;
            border-radius: 20px;

            &:hover {
                background: $quinary-bg;
                color: $text-color;
            }
            @include md(true) {
                border-radius: 10px;
                height: 40px;
                width: 40px;
                display: flex;
                justify-content: center;
                align-items: center;
                .text {
                    display: none;
                }
                .iconify {
                    width: 20px;
                    height: 20px;
                }
            }
        }
    }

    .review {
        margin-top: 10px;
    }
}
</style>
