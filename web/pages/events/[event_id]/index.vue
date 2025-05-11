<template>
    <div class="event-page">
        <UModal
            v-model:open="interestedFriendsModalOpened"
            title="Друзья идущие на событие"
        >
            <template #body>
                <div class="flex flex-col gap-2">
                    <nuxt-link
                        class="user-item"
                        v-for="friend in friendsInterested"
                        :key="friend.id"
                        @click="interestedFriendsModalOpened = false"
                        :to="{
                            name: routesNames.usersId,
                            params: { id: friend.id },
                        }"
                    >
                        <UAvatar
                            :src="friend.image"
                            :alt="friend.name"
                            size="lg"
                        />
                        <div class="user-item-info">
                            <div class="name">
                                {{ friend.name }}
                            </div>
                        </div>
                    </nuxt-link>
                </div>
            </template>
        </UModal>
        <UModal
            v-model:open="inviteFriendModalOpened"
            title="Пригласить друга"
            :ui="{ content: contentInviteFriendClass }"
        >
            <template #body>
                <div
                    :class="[
                        'flex flex-col gap-2',
                        { 'h-full': searchFriends.length === 0 },
                    ]"
                >
                    <app-input
                        v-model="inviteFriendName"
                        placeholder="Введите имя"
                    />
                    <div
                        :class="[
                            'flex flex-col gap-2',
                            { 'h-full': searchFriends.length === 0 },
                        ]"
                    >
                        <div
                            class="user-item"
                            v-for="friend in searchFriends"
                            :key="friend.id"
                        >
                            <UAvatar
                                :src="friend.image"
                                :alt="friend.name"
                                size="lg"
                            />
                            <div class="user-item-info">
                                <div class="name">
                                    {{ friend.name }}
                                </div>
                            </div>
                            <div
                                v-if="!friend.already_interested"
                                :class="[
                                    'invite-button',
                                    { invited: friend.invited },
                                ]"
                                @click="() => toggleInviteFriend(friend)"
                            >
                                {{
                                    friend.invited ? "Приглашен" : "Пригласить"
                                }}
                            </div>
                            <div v-else class="invite-button invited">
                                Уже идет
                            </div>
                        </div>

                        <div
                            class="text-md text-gray-500 text-center h-full flex items-center justify-center"
                            v-if="searchFriends.length === 0"
                        >
                            Ничего не найдено
                        </div>
                    </div>
                </div>
            </template>
        </UModal>
        <events-users-modal
            v-model:open="showUsersModalOpened"
            :event-id="event.id"
        />
        <div class="event-block">
            <div class="event-block-head">
                <UBreadcrumb :items="sectionsBreadcrumb" class="breadcrumb" />
                <div
                    :class="['invite-friend', { disabled: event.is_passed }]"
                    v-click-logined="inviteFriend"
                >
                    Пригласить друга
                </div>
            </div>
            <div class="event-image-detail" v-if="event.detail_image">
                <img :src="event.detail_image" />
            </div>
            <div class="event-info">
                <div class="head">
                    <div class="head-info">
                        <nuxt-link
                            class="cartegory"
                            :to="{
                                name: routesNames.categoriesCategoryId,
                                params: { category_id: event.category.id },
                            }"
                        >
                            {{ event.category.name }}
                        </nuxt-link>
                        <div class="name">
                            {{ event.name }}
                        </div>
                        <div class="tags">
                            <div
                                :class="[
                                    'tag format',
                                    { online: event.online },
                                ]"
                            >
                                {{ event.online ? "Онлайн" : "Оффлайн" }}
                            </div>

                            <div
                                class="tag format online no-pointer"
                                v-if="event.online"
                            >
                                Город: {{ event.city.name }}
                            </div>
                            <div
                                class="tag date-outline no-pointer flex items-center gap-1"
                                v-if="event.rating"
                            >
                                Рейтинг: {{ event.rating }}
                                <Icon name="material-symbols:star" size="16" />
                            </div>
                            <div
                                class="tag date"
                                @click="showUsersModalOpened = true"
                            >
                                {{ event.users_count }}
                                {{
                                    usePluralize(event.users_count, [
                                        "участник",
                                        "участника",
                                        "участников",
                                    ])
                                }}
                            </div>
                            <div class="tag date no-pointer">
                                {{ getDateString(event) }}
                            </div>
                            <nuxt-link
                                v-for="tag in event.tags"
                                :key="tag.id"
                                class="tag"
                                :to="{
                                    name: routesNames.tagsTagId,
                                    params: { tag_id: tag.id },
                                }"
                            >
                                {{ tag.name }}
                            </nuxt-link>
                        </div>
                    </div>
                    <div class="head-actions">
                        <div
                            :class="['favorite', { active: is_favorite }]"
                            v-click-logined="toggleFavorite"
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
                        <a
                            class="url action"
                            v-if="event.link"
                            :href="event.link"
                            target="_blank"
                        >
                            <div class="incons-wrapper">
                                <Icon name="material-symbols:globe" />
                            </div>
                        </a>
                        <nuxt-link
                            class="edit action"
                            v-if="authStore.isModeratorOrAdmin"
                            :to="{
                                name: routesNames.lk.eventId.index,
                                params: {
                                    event_id: event.id,
                                },
                            }"
                        >
                            <div class="incons-wrapper">
                                <Icon name="material-symbols:edit" />
                            </div>
                        </nuxt-link>
                    </div>
                </div>
                <UAvatarGroup
                    v-if="friendsInterested"
                    :max="3"
                    @click="interestedFriendsModalOpened = true"
                    class="cursor-pointer mt-auto"
                >
                    <UAvatar
                        v-for="friend in friendsInterested"
                        :key="friend.id"
                        :src="friend.image"
                        :alt="friend.name"
                    />
                </UAvatarGroup>
                <div class="description" v-if="event.description">
                    {{ event.description }}
                </div>
                <div class="location" v-if="!event.online">
                    <div class="label">Место проведения</div>
                    <div class="value">
                        {{ event.location }}
                    </div>
                </div>
                <EventsMap
                    :coordinates="event.coordinates"
                    v-if="event.coordinates"
                    :popupContent="event.location"
                />
                <div class="title-comments">
                    <p>Отзывы и оценки</p>
                    <Icon name="material-symbols:chevron-right-rounded" />
                    <div
                        v-click-logined="() => (OpenReviewModal = true)"
                        class="evaluate"
                    >
                        Оценить
                    </div>
                </div>
                <div class="flex flex-col">
                    <Comment
                        :comment="comment"
                        v-for="comment in showedReviews"
                        :edit="authStore.userData?.id == comment.user.id"
                    />
                </div>
                <UModal
                    v-model:open="OpenReviewModal"
                    :title="
                        userReview
                            ? 'Редактировать отзыв'
                            : 'Оставьте свой отзыв'
                    "
                >
                    <template #body>
                        <div class="flex gap-2 flex-col">
                            <div
                                class="rating-container flex flex-row justify-center"
                            >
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
                                    <Icon
                                        class="no-outline"
                                        name="material-symbols:star"
                                    />
                                </div>
                            </div>
                            <app-input
                                placeholder="Опишите свои впечатления от мероприятия"
                                v-model="textareaText"
                                type="textarea"
                                rows="10"
                                maxlength="500"
                            />
                            <app-button
                                @click="createReview"
                                :active="reviewButtonActive"
                            >
                                Отправить
                            </app-button>
                        </div>
                    </template>
                </UModal>
            </div>
        </div>
    </div>
</template>
<script setup>
import {
    EventService,
    UsersService,
    EventInvitationsService,
    EventsReviewsService,
} from "@/client";
import { routesNames } from "@typed-router";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
const appConfig = useAppConfig();
const OpenReviewModal = ref(false);
const textareaText = ref("");
const showUsersModalOpened = ref(false);
const rating = ref(0);
const ratingSelected = ref(false);

const modalUi = appConfig.ui;
const { event_id } = useRoute().params;
const reviews = await EventService.getEventReviewsEventsEventIdReviewsGet(
    event_id,
    1
);
const userReview = ref(null);
const showedReviews = computed(() => {
    if (!authStore.logined) return reviews.slice(0, 3);
    let filteredReviews = reviews.filter(
        (review) => review.user.id !== authStore.userData.id
    );
    if (userReview.value) {
        filteredReviews.unshift(userReview.value);
    }
    return filteredReviews.slice(0, 4);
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
const event = await EventService.getEventEventsEventIdGet(event_id);
const { $toast } = useNuxtApp();
const inviteFriend = () => {
    if (event.is_passed) {
        $toast.error("Событие уже прошло");
        return;
    }
    inviteFriendModalOpened.value = true;
};
const reviewButtonActive = computed(
    () =>
        rating.value > 0 &&
        ratingSelected.value &&
        textareaText.value.length &&
        (userReview.value
            ? textareaText.value !== userReview.value.text ||
              rating.value !== userReview.value.rating
            : true)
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
                    event_id,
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
const sectionsBreadcrumb = [
    {
        label: event.counterparty.last_accepted_request.name,
        to: {
            name: routesNames.organizationsOrganizationId,
            params: { organization_id: event.counterparty.id },
        },
    },
    {
        label: event.name,
        to: {
            name: routesNames.eventsEventId,
            params: { event_id: event.id },
        },
    },
];
const is_favorite = ref(event.interested_status.interested);
const friendsInterested = ref([]);
const toggleFavorite = async () => {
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
const inviteFriendModalOpened = ref(false);
const interestedFriendsModalOpened = ref(false);
const inviteFriendName = ref("");
watch(inviteFriendModalOpened, (value) => {
    if (value) {
        inviteFriendName.value = "";
    }
});
const inviteFriendNameDebounced = useDebounce(inviteFriendName, 100);
const invitations = ref([]);
const searchFriends = ref([]);
const getFilteredFriends = async (value) => {
    const friends = await UsersService.getFriendsUsersFriendsGet(value, 1);
    return friends.map((friend) => ({
        ...friend,
        already_interested: friendsInterested.value.some(
            (user) => user.id === friend.id
        ),
        invited: invitations.value.some(
            (user) => user.to_user.id === friend.id
        ),
    }));
};
watch(
    () => authStore.logined,
    async (value) => {
        if (value) {
            // invitations.value =
            //     await EventInvitationsService.getEventInvitationsUsersEventsInvitationsEventIdGet(
            //         event.id
            //     );
            // friendsInterested.value =
            //     await EventService.getEventFriendsEventsEventIdUsersAcceptedFriendsGet(
            //         event.id
            //     );
            searchFriends.value = await getFilteredFriends(
                inviteFriendName.value
            );
            userReview.value =
                await EventService.getMyEventReviewEventsEventIdReviewsMyGet(
                    event.id
                );
        }
    },
    { immediate: true }
);

watch(
    inviteFriendNameDebounced,
    async (value) => {
        if (!authStore.logined) return;
        searchFriends.value = await getFilteredFriends(value);
    },
    { immediate: true }
);
const contentInviteFriendClass =
    modalUi.modal.variants.fullscreen.false.content + " h-full !max-h-[500px]";
const toggleInviteFriend = async (friend) => {
    if (friend.invited) {
        let invitation_id = invitations.value.find(
            (invitation) => invitation.to_user.id === friend.id
        ).id;
        await EventInvitationsService.deleteEventInvitationEventsInvitationsEventInvitationIdDelete(
            invitation_id
        );
        invitations.value = invitations.value.filter(
            (invitation) => invitation.id !== invitation_id
        );
    } else {
        const invitation =
            await EventInvitationsService.createEventInvitationEventsInvitationsPost(
                event.id,
                friend.id
            );
        invitations.value.push(invitation);
    }
    searchFriends.value = searchFriends.value.map((user) => {
        if (user.id === friend.id) {
            return { ...user, invited: !friend.invited };
        }
        return user;
    });
};
</script>
<style scoped lang="scss">
.user-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px;
    border-radius: 10px;
    border: 1px solid $tertiary-bg;

    cursor: pointer;

    &:hover {
        border-color: $text-color;
    }

    .user-item-info {
        display: flex;
        flex-direction: column;
        gap: 5px;
        min-width: 0;

        .name {
            font-size: 16px;
            color: $text-color-secondary;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            max-width: 180px;
            display: block;
        }
    }

    .invite-button {
        font-size: 14px;
        color: white;
        margin-left: auto;
        cursor: pointer;
        padding: 3px 10px;
        background-color: $text-color;
        border-radius: 8px;
        border: 1px solid transparent;

        &:hover {
            background-color: $text-color-secondary;
        }

        &.invited {
            background-color: transparent;
            color: $text-color-secondary;
            border-color: $text-color-secondary;
        }
    }
}

.event-page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    width: 100%;
    align-items: center;

    @include md(true) {
        padding: 0;
    }

    .event-block {
        display: flex;
        flex-direction: column;
        gap: 10px;
        max-width: 1000px;
        width: 100%;

        @include md(true) {
            gap: 0px;
        }

        .event-block-head {
            display: flex;
            gap: 10px;
            justify-content: space-between;
            align-items: center;

            .invite-friend {
                font-size: 14px;
                color: white;
                cursor: pointer;
                padding: 5px 10px;
                background-color: $text-color;
                border-radius: 10px;
                user-select: none;
                white-space: nowrap;

                &:hover {
                    background-color: $text-color-secondary;
                }

                @include md(true) {
                    margin-right: 10px;
                }

                &.disabled {
                    background-color: $accent-light;
                    color: $text-color-secondary;
                }
            }
        }

        .breadcrumb {
            @include md(true) {
                padding: 20px;
            }
        }

        .event-image-detail {
            display: flex;
            justify-content: center;

            img {
                width: 100%;
                max-height: 400px;
                object-fit: cover;
                height: auto;
                border-radius: 20px;

                @include md(true) {
                    border-radius: 0px;
                    min-height: 300px;
                }
            }
        }

        &:has(.event-image-detail) {
            .event-info {
                margin-left: 10px;
                margin-right: 10px;
            }

            .description {
                margin-left: 5px;
            }

            .breadcrumb {
                @include md {
                    margin-left: 10px;
                }
            }
        }

        .event-info {
            display: flex;
            flex-direction: column;
            margin-top: 5px;
            gap: 5px;

            @include md(true) {
                padding: 10px;
                padding-top: 20px;
            }

            .head {
                display: flex;
                justify-content: space-between;

                .head-info {
                    display: flex;
                    flex-direction: column;
                    gap: 5px;

                    .cartegory {
                        font-size: 14px;
                        color: $text-color-secondary;
                        text-decoration: none;
                        cursor: pointer;
                        width: fit-content;
                    }

                    .name {
                        font-size: 24px;
                        font-weight: bold;
                        color: #333;
                    }

                    .tags {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 5px;

                        .tag {
                            background-color: $tertiary-bg;
                            padding: 3px 10px;
                            border-radius: 15px;
                            font-size: 14px;
                            color: #555;
                            text-decoration: none;
                            cursor: pointer;
                            &.no-pointer {
                                cursor: default;
                            }
                            &.date,
                            &:hover {
                                background-color: $text-color;
                                color: white;
                            }
                            &.date-outline {
                                background-color: transparent;
                                color: $text-color;
                                border: 1px solid $text-color;
                            }

                            &.format {
                                cursor: default;
                                background-color: hsl(101, 100%, 60%);
                                color: $text-color;

                                &.online {
                                    background-color: hsl(0, 100%, 60%);
                                    color: #fff;
                                }
                            }
                        }
                    }
                }

                .head-actions {
                    display: flex;
                    align-items: flex-end;
                    flex-direction: column;

                    gap: 10px;

                    .action .incons-wrapper .iconify {
                        opacity: 1 !important;
                    }

                    .action,
                    .favorite {
                        width: 35px;
                        height: 35px;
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

                            .iconify {
                                position: absolute;
                                top: 0;
                                left: 0;
                                width: 100%;
                                height: 100%;
                                color: black;
                                opacity: 0;
                            }

                            @include md(true) {
                                display: none;
                            }
                        }
                    }

                    @include md {
                        padding-right: 10px;
                    }
                }

                @include md(true) {
                    flex-direction: column;

                    gap: 10px;

                    .head-actions {
                        width: 100%;

                        .action,
                        .favorite {
                            height: min-content;
                            padding: 8px 10px;

                            &.active::before {
                                content: "Убрать из избранного";
                            }

                            &::before {
                                white-space: nowrap;
                                content: "Добавить в избранное";
                            }

                            &.active {
                                background-color: $text-color;
                                color: white;
                            }

                            width: 100% !important;
                            display: flex;
                            gap: 10px;
                            border: 1px solid $text-color;
                        }

                        .url {
                            &::before {
                                content: "Внешний ресурс";
                            }
                        }

                        .edit {
                            &::before {
                                content: "Редактировать";
                            }
                        }
                    }
                }
            }

            .description {
                font-size: 16px;
                color: $text-color-secondary;

                margin-top: 10px;
            }

            .location {
                display: flex;
                flex-direction: column;
                gap: 5px;
                margin-top: 10px;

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
        }

        @include md {
            &:not(:has(.event-image-detail)) {
                gap: 20px;
            }
        }

        .title-comments {
            display: flex;
            margin-top: 20px;
            flex-direction: row;
            align-items: center;

            .iconify {
                width: 30px;
                height: 30px;
            }

            .evaluate {
                display: flex;
                align-items: center;
                border: 1px solid black;
                border-radius: 20px;
                background: black;
                color: white;
                user-select: none;
                cursor: pointer;
                margin-left: auto;
                font-size: 14px;
                text-align: center;
                padding: 5px 10px;
                height: min-content;
            }

            p {
                font-size: 24px;
                font-weight: bolder;
            }
        }
    }
}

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
