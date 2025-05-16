<template>
    <UModal
        v-model:open="OpenReviewModal"
        :title="userReview ? 'Редактировать отзыв' : 'Оставьте свой отзыв'"
    >
        <template #body>
            <div class="flex gap-2 flex-col">
                <div class="rating-container flex flex-row justify-center">
                    <div
                        :class="[
                            'star flex flex-row',
                            { active: index <= rating },
                        ]"
                        @click="
                            () => {
                                ratingSelected = true;
                                rating = index;
                            }
                        "
                        @mouseover="
                            () => {
                                if (!ratingSelected) {
                                    rating = index;
                                }
                            }
                        "
                        @mouseleave="
                            () => {
                                if (!ratingSelected) {
                                    rating = 0;
                                }
                            }
                        "
                        v-for="index in 5"
                    >
                        <Icon
                            class="outline"
                            name="material-symbols:star-outline"
                        />
                        <Icon class="no-outline" name="material-symbols:star" />
                    </div>
                </div>
                <app-input
                    placeholder="Опишите свои впечатления от мероприятия"
                    v-model="textareaText"
                    type="textarea"
                    rows="10"
                    maxlength="500"
                />
                <app-button @click="createReview" :active="reviewButtonActive">
                    Отправить
                </app-button>
            </div>
        </template>
    </UModal>
</template>
<script setup>
const rating = ref(0);
import { EventsReviewsService, EventService } from "@/client";
const { $toast } = useNuxtApp();
const ratingSelected = ref(false);
const textareaText = ref("");

const props = defineProps({
    open: { type: Boolean, required: false },
    userReview: { type: Object, required: false },
    event_id: { type: String, required: false },
});
const emit = defineEmits(["update:open", "update:userReview"]);
const OpenReviewModal = computed({
    get: () => props.open,
    set: (value) => {
        emit("update:open", value);
    },
});
const userReview = computed({
    get: () => props.userReview,
    set: (value) => {
        emit("update:userReview", value);
    },
});
watch(OpenReviewModal, () => {
    if (!userReview.value) {
        rating.value = 0;
        ratingSelected.value = false;
        textareaText.value = "";
    } else {
        rating.value = userReview.value.rating;
        ratingSelected.value = true;
        textareaText.value = userReview.value.text;
    }
});
const reviewButtonActive = computed(
    () =>
        !!(
            rating.value > 0 &&
            ratingSelected.value &&
            textareaText.value.length &&
            (userReview.value
                ? textareaText.value !== userReview.value.text ||
                  rating.value !== userReview.value.rating
                : true)
        )
);
const createReview = async () => {
    if (!reviewButtonActive.value) return;
    try {
        if (userReview.value) {
            userReview.value =
                await EventsReviewsService.updateEventReviewEventsReviewsReviewIdPut(
                    userReview.value.id,
                    {
                        text: textareaText.value,
                        rating: rating.value,
                    }
                );
        } else {
            userReview.value =
                await EventService.createEventReviewEventsEventIdReviewsPost(
                    props.event_id,
                    {
                        text: textareaText.value,
                        rating: rating.value,
                    }
                );
        }

        OpenReviewModal.value = false;
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
    }
};
</script>
<style lang="scss" scoped>
.star {
    position: relative;
    width: 40px;
    height: 40px;
    color: black;
    cursor: pointer;

    &.active {
        .outline {
            opacity: 0 !important;
        }

        .no-outline {
            opacity: 1 !important;
        }
    }

    .iconify {
        position: absolute;
        width: 100%;
        height: 100%;
        opacity: 0;

        &.outline {
            opacity: 1;
        }

        &.no-outline {
            opacity: 0;
        }
    }
}
</style>
