<template>
    <div class="event-page">
        <events-friend-sessions-modal
            v-model:open="friendsRegistrationsModalOpened"
            :sessions="friendsSessions"
            :event="event"
            v-if="friendsSessions.length > 0 && event.periodic"
        />
        <events-friend-sessions-modal-session-modal
            v-model:open="friendsRegistrationsModalOpened"
            :session="friendsSessions[0]"
            :event="event"
            v-if="friendsSessions.length > 0 && !event.periodic"
        />
        <events-share-modal v-model:open="shareModalOpen" :event="event" />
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
                            class="item"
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
                        <div class="info-wrapper flex flex-row items-center">
                            <nuxt-link
                                class="cartegory"
                                :to="{
                                    name: routesNames.categoriesCategoryId,
                                    params: { category_id: event.category.id },
                                }"
                            >
                                {{ event.category.name }}
                            </nuxt-link>
                            <div class="actions-wrapper ml-[auto]">
                                <div class="head-actions">
                                    <div
                                        :class="[
                                            'favorite',
                                            { active: is_favorite },
                                        ]"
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
                                    <div
                                        class="share action"
                                        v-click-logined="
                                            () => {
                                                shareModalOpen = true;
                                            }
                                        "
                                    >
                                        <div class="incons-wrapper">
                                            <Icon
                                                name="material-symbols:share"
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
                                            <Icon
                                                name="material-symbols:globe"
                                            />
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
                                            <Icon
                                                name="material-symbols:edit"
                                            />
                                        </div>
                                    </nuxt-link>
                                    <app-button
                                        class="!min-h-[30px]"
                                        :active="!event.is_passed"
                                    >
                                        Я пойду
                                    </app-button>
                                </div>
                            </div>
                        </div>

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
                                В избранном у {{ event.interested_users_count }}
                                {{
                                    usePluralize(event.interested_users_count, [
                                        "пользователя",
                                        "пользователя",
                                        "пользователей",
                                    ])
                                }}
                            </div>
                            <div
                                class="tag date date-outline friends"
                                v-if="friendsCount"
                                @click="friendsRegistrationsModalOpened = true"
                            >
                                {{
                                    usePluralize(friendsCount, [
                                        "Идет",
                                        "Идут",
                                        "Идут",
                                    ])
                                }}
                                {{ friendsCount }}
                                {{
                                    usePluralize(friendsCount, [
                                        "друг",
                                        "друга",
                                        "друзей",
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
                </div>

                <div class="description" v-if="event.description">
                    {{ event.description }}
                </div>
            </div>

            <ExpertsBlock />
            <div class="event-info">
                <SessionsBlock :event_id="event_id"></SessionsBlock>
                <div class="location" v-if="!event.online">
                    <div class="label">Место проведения</div>
                    <div class="value">
                        {{ event.location }}
                    </div>
                </div>
            </div>

            <ExpertsBlock />
            <div class="event-info">
                <SessionsBlock :event_id="event_id"></SessionsBlock>
                <EventsMap
                    :coordinates="event.coordinates"
                    v-if="event.coordinates"
                    :popupContent="event.location"
                />
                <div class="title-comments">
                    <nuxt-link
                        :to="{
                            name: routesNames.eventsEventIdReviews,
                            params: { event_id },
                        }"
                        class="linkCommentPage flex flex-row items-center"
                    >
                        <p>Отзывы и оценки</p>
                        <Icon name="material-symbols:chevron-right-rounded" />
                    </nuxt-link>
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
                        @update:comment="updateComment"
                        v-for="comment in showedReviews"
                        :edit="authStore.userData?.id == comment.user.id"
                        @delete="() => (userReview = null)"
                    />
                </div>

                <EditReviewModal
                    v-model:open="OpenReviewModal"
                    v-model:userReview="userReview"
                    :event_id="event.id"
                />
            </div>
        </div>
    </div>
</template>
<script setup>
import { EventService } from "@/client";
import { routesNames } from "@typed-router";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
const appConfig = useAppConfig();
const OpenReviewModal = ref(false);
const showUsersModalOpened = ref(false);
const shareModalOpen = ref(false);
const modalUi = appConfig.ui;
const { event_id } = useRoute().params;
onMounted(async () => {
    await EventService.createEventViewEventsEventIdViewsPost(event_id);
});
const reviews = ref(
    await EventService.getEventReviewsEventsEventIdReviewsGet(event_id, 1)
);
const userReview = ref(null);
const friendsSessions = ref([]);

const event = await EventService.getEventEventsEventIdGet(event_id);
const { $toast } = useNuxtApp();
const inviteFriend = () => {
    if (event.is_passed) {
        $toast.error("Событие уже прошло");
        return;
    }
    inviteFriendModalOpened.value = true;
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
const friendsRegistrationsModalOpened = ref(false);
const searchFriends = ref([]);

const friendsCount = ref(0);

watch(
    () => authStore.logined,
    async (value) => {
        if (value) {
            friendsCount.value =
                await EventService.getEventRegistrationsFriendsCountEventsEventIdRegistrationsFriendsCountGet(
                    event.id
                );

            userReview.value =
                await EventService.getMyEventReviewEventsEventIdReviewsMyGet(
                    event.id
                );
            friendsSessions.value =
                await EventService.getEventRegistrationsFriendsEventsEventIdSessionsFriendsGet(
                    event.id
                );
        }
    },
    { immediate: true }
);
const showedReviews = computed(() => {
    if (!authStore.logined) {
        return reviews.value.slice(0, 3);
    } else {
        let filteredReviews = reviews.value.filter(
            (review) => review.user.id !== authStore.userData.id
        );
        if (userReview.value) {
            filteredReviews.unshift(userReview.value);
        }
        return filteredReviews.slice(0, 4);
    }
});

const contentInviteFriendClass =
    modalUi.modal.variants.fullscreen.false.content + " h-full !max-h-[500px]";

const updateComment = (comment) => {
    if (comment.id === userReview.value.id) {
        userReview.value = comment;
    }
    reviews.value = reviews.value.map((c) => {
        if (c.id === comment.id) {
            return comment;
        }
        return c;
    });
};
</script>
<style scoped lang="scss">
.item {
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
                    width: 100%;
                    flex-direction: column;
                    gap: 10px;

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
                        line-height: normal;
                        color: #333;
                    }

                    .tags {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 5px;

                        .tag {
                            background-color: $tertiary-bg;
                            padding: 3px 10px;
                            border-radius: 10px;
                            font-size: 14px;
                            color: #555;
                            text-decoration: none;
                            cursor: pointer;
                            user-select: none;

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

                            &.friends {
                                background-color: transparent;
                            }

                            @include md(true) {
                                flex-grow: 1;
                                text-align: center;
                                display: flex;
                                justify-content: center;
                                align-items: center;
                            }

                            @include sm(true) {
                                padding: 8px 16px;
                            }
                        }
                    }
                }

                .head-actions {
                    display: flex;
                    align-items: flex-end;
                    flex-direction: row;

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
            cursor: pointer;

            .linkCommentPage:hover {
                color: red;

                .iconify {
                    margin-left: 10px;
                    transition: 0.2s;
                }
            }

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
</style>
