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
                    v-if="!event.is_passed && !event.periodic"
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
                        <div
                            class="info-wrapper flex flex-row justify-between items-center"
                            id="category"
                        >
                            <nuxt-link
                                class="cartegory"
                                :to="{
                                    name: routesNames.categoriesCategoryId,
                                    params: {
                                        category_id: event.category.id,
                                    },
                                }"
                            >
                                {{ event.category.name }}
                            </nuxt-link>

                            <Teleport
                                to="#head-info-teleport"
                                :disabled="$viewport.isGreaterOrEquals('md')"
                                v-if="mounted"
                            >
                                <div class="head-actions ml-auto">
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
                                        class="action"
                                        @click="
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
                                        v-if="canEdit"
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
                                    <template
                                        v-if="
                                            !event.is_passed && !event.periodic
                                        "
                                    >
                                        <app-button
                                            v-if="!sessions[0].status"
                                            v-click-logined="
                                                () =>
                                                    (selectedSession =
                                                        sessions[0])
                                            "
                                            class="md:!min-h-[30px] register-button"
                                            active
                                        >
                                            Я пойду
                                        </app-button>
                                        <app-button
                                            v-else
                                            active
                                            outline
                                            @click="
                                                deleteEventRegistrationModalOpened = true
                                            "
                                            class="md:!min-h-[30px] register-button"
                                        >
                                            Отменить регистрацию
                                        </app-button>
                                        <RegistrationCancelModal
                                            :event="event"
                                            :session="sessions[0]"
                                            v-model:open="
                                                deleteEventRegistrationModalOpened
                                            "
                                            @deleted="
                                                () =>
                                                    updateSessionStatus({
                                                        ...sessions[0],
                                                        status: null,
                                                    })
                                            "
                                        />
                                    </template>
                                </div>
                            </Teleport>
                            <RegistrationSessionModal
                                @submit="updateSessionStatus"
                                :event="event"
                                v-model:session="selectedSession"
                            />
                        </div>

                        <div class="name">
                            <span class="name-text">{{ event.name }}</span>
                            <Teleport
                                to="#category"
                                :disabled="$viewport.isGreaterOrEquals('md')"
                                v-if="mounted"
                            >
                                <div class="views">
                                    <Icon
                                        name="material-symbols:visibility"
                                        size="16"
                                    />
                                    <div class="count">
                                        {{ event.views_count }}
                                    </div>
                                </div>
                            </Teleport>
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
                        <div id="head-info-teleport"></div>
                    </div>
                </div>

                <div class="description" v-if="event.description">
                    {{ event.description }}
                </div>
            </div>
            <ExpertsBlock />
            <div class="event-info"></div>
            <div
                class="divider"
                v-if="!event.is_passed && event.periodic"
            ></div>
            <div class="event-info">
                <SessionsBlock
                    :sessions="sessions"
                    :event="event"
                    v-if="!event.is_passed && event.periodic"
                    @submit="updateSessionStatus"
                >
                </SessionsBlock>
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
                    <review-card
                        :comment="comment"
                        @update:comment="updateComment"
                        v-for="comment in showedReviews"
                        :edit="authStore.userData?.id == comment.user.id"
                        @delete="() => deleteComment(comment)"
                        :delete-button="canEdit"
                    />
                </div>
            </div>
            <div class="divider" v-if="false"></div>

            <div class="event-info">
                <review-edit-modal
                    v-model:open="OpenReviewModal"
                    v-model:userReview="userReview"
                    :event_id="event.id"
                />
            </div>
        </div>
    </div>
</template>
<script setup>
import {
    EventService,
    EventRegistrationStatus,
    EventsSessionsService,
    EventsSessionsRegistrationsService,
} from "@/client";
import { routesNames } from "@typed-router";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
const selectedSession = ref(null);
const OpenReviewModal = ref(false);
const showUsersModalOpened = ref(false);
const shareModalOpen = ref(false);
const appConfig = useAppConfig();
const modalUi = appConfig.ui;

const { event_id } = useRoute().params;
const sessions = ref(
    await EventService.getEventSessionsEventsEventIdSessionsGet(event_id, true)
);
const deleteEventRegistrationModalOpened = ref(false);
const updateSessionStatus = async (session) => {
    if (session.status == EventRegistrationStatus.PENDING) {
        await EventsSessionsService.registerToEventSessionEventsSessionsSessionIdRegistrationsPost(
            session.id
        );
    }

    sessions.value = sessions.value.map((session_) => {
        if (session_.id === session.id) {
            return session;
        }
        return session_;
    });
    deleteEventRegistrationModalOpened.value = false;
};
const mounted = ref(false);
onMounted(async () => {
    mounted.value = true;
    await EventService.createEventViewEventsEventIdViewsPost(event_id);
});
const reviews = ref(
    await EventService.getEventReviewsEventsEventIdReviewsGet(event_id, 1)
);
const userReview = ref(null);
const friendsSessions = ref([]);
const canEdit = ref(false);
const event = await EventService.getEventEventsEventIdGet(event_id);
useSeoMeta({
    title: event.name,
    meta: [
        {
            name: "description",
            content: event.description,
        },
        {
            property: "og:title",
            content: event.name,
        },
        {
            property: "og:image",
            content: event.detail_image,
        },
        {
            property: "og:description",
            content: event.description,
        },
    ],
});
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
            canEdit.value =
                await EventService.canEditEventEventsEventIdCanEditGet(
                    event_id
                );
        }
    },
    { immediate: true }
);
const showedReviews = computed(() => {
    if (!authStore.logined) {
        return reviews.value.slice(0, 2);
    } else {
        let filteredReviews = reviews.value.filter(
            (review) => review.user.id !== authStore.userData.id
        );
        if (userReview.value) {
            filteredReviews.unshift(userReview.value);
            return filteredReviews.slice(0, 3);
        }
        return filteredReviews.slice(0, 2);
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
const deleteComment = (comment) => {
    if (comment.id === userReview.value?.id) {
        userReview.value = null;
    }
    reviews.value = reviews.value.filter((item) => item.id !== comment.id);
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

        .divider {
            width: 100%;
            height: 15px;
            margin-top: 10px;
            border-top: 2px solid #333;

            @include md {
                margin-inline: 10px;
            }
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
                @include md {
                    margin-left: 10px;
                }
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
            gap: 5px;

            @include md(true) {
                padding: 10px;
            }

            &:first-child {
                margin-top: 5px;

                @include md(true) {
                    padding-top: 20px;
                }
            }

            .head {
                display: flex;
                justify-content: space-between;

                .head-info {
                    display: flex;
                    width: 100%;
                    flex-direction: column;
                    gap: 10px;

                    .views {
                        display: inline-flex;
                        gap: 5px;
                        font-size: 12px;

                        align-items: center;
                        color: $text-color-tertiary;

                        margin-left: 10px;

                        @include md(true) {
                            display: flex;
                        }

                        .iconify {
                            width: 13px;
                            height: 13px;
                            display: inline-block;
                        }

                        .count {
                            display: inline-block;
                        }
                    }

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

                        @include md {
                            display: flex;

                            .name-text {
                                display: flex;
                                margin-right: auto;
                            }

                            .count {
                                margin-right: 10px;
                            }
                        }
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
                                padding: 8px 16px;
                            }
                        }
                    }
                }

                .head-actions {
                    display: flex;
                    flex-direction: row;
                    align-items: flex-end;
                    gap: 10px;

                    @include md(true) {
                        display: grid;
                        grid-template-columns: repeat(2, 1fr);
                    }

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
                            display: flex;
                            justify-content: center;
                            align-items: center;
                            position: relative;
                            width: 25px;
                            height: 25px;

                            @include md {
                                width: 30px;
                                height: 30px;
                            }

                            .iconify {
                                position: absolute;
                                top: 0;
                                left: 0;
                                width: 100%;
                                height: 100%;
                                color: black;
                                opacity: 0;
                            }
                        }
                    }
                }

                @include md(true) {
                    flex-direction: column;

                    gap: 10px;

                    .register-button {
                        grid-row: 3;
                        grid-column: 1 / -1;
                    }

                    .head-actions {
                        width: 100%;

                        .edit {
                            grid-row: 2;
                            grid-column: 2;
                        }

                        &:not(:has(.url)) .edit {
                            grid-column: 1 / -1;
                        }

                        &:not(:has(.edit)) .url {
                            grid-column: 1 / -1;
                        }

                        .action,
                        .favorite {
                            height: min-content;
                            padding: 8px 10px;

                            &.active {
                                background-color: $text-color;
                                color: white;

                                .iconify {
                                    color: white;
                                }
                            }

                            width: 100% !important;
                            display: flex;
                            gap: 10px;
                            border: 1px solid $text-color;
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

                p {
                    color: red;
                }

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
