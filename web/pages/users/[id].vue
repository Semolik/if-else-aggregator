<template>
    <div class="user-page">
        <div class="user-page-head">
            <div class="avatar">
                <img v-if="user.image" :src="user.image" alt="avatar" />
                <div v-else class="no-avatar">
                    <Icon name="material-symbols:person" />
                </div>
            </div>
            <div class="user-name">
                {{ user.name }}
            </div>

            <div
                class="friends-buttons"
                v-if="!(authStore?.userData?.id === user.id)"
            >
                <app-button
                    v-if="authStore.isModeratorOrAdmin"
                    class="friend-button"
                    active
                    @click="editUserModalOpened = true"
                >
                    Редактировать
                </app-button>
                <app-button
                    v-if="user.status?.request_accepted"
                    class="friend-button accepted"
                    active
                    v-click-logined="toggleFriend"
                >
                    Уже в друзьях
                </app-button>
                <app-button
                    v-else-if="
                        user.status?.request_sent &&
                        user.status?.request_sent_by_me
                    "
                    v-click-logined="toggleFriend"
                    class="friend-button pending"
                    active
                >
                    Отменить заявку
                </app-button>

                <template
                    v-else-if="
                        user.status?.request_sent &&
                        !user.status?.request_sent_by_me
                    "
                >
                    <app-button
                        class="friend-button accept"
                        active
                        v-click-logined="acceptFriendRequest"
                    >
                        Принять
                    </app-button>
                    <app-button
                        class="friend-button decline"
                        active
                        v-click-logined="declineFriendRequest"
                    >
                        Отклонить
                    </app-button>
                </template>

                <app-button
                    v-else
                    class="friend-button add"
                    active
                    v-click-logined="toggleFriend"
                >
                    Добавить в друзья
                </app-button>
            </div>
            <UModal
                v-model:open="editUserModalOpened"
                title="Редактировать пользователя"
            >
                <template #body>
                    <user-edit
                        :user-id="user.id"
                        @update-user-data="
                            (newUserData) => {
                                user = { ...user, ...newUserData };
                            }
                        "
                    />
                </template>
            </UModal>
        </div>
        <div class="page-content">
            <div v-if="!canShowEvents" class="events-private">
                Пользователь скрыл мероприятия
            </div>
            <div v-if="events.length === 0" class="no-events">
                Нет мероприятий
            </div>
            <div class="events-title" v-if="events.length > 0">
                Мероприятия в избранном
            </div>
            <div class="events" ref="scrollContainer" v-auto-animate>
                <events-card
                    v-for="event in events"
                    :key="event.id"
                    :event="event"
                    :to="{
                        name: routesNames.eventsEventId,
                        params: { event_id: event.id },
                    }"
                />
            </div>
        </div>
    </div>

    <UModal v-model:open="confirmRemoveModalOpened" title="Удалить из друзей?">
        <template #body>
            <p>Вы уверены, что хотите удалить этого пользователя из друзей?</p>
            <div class="grid gap-2 mt-4 grid-cols-2">
                <app-button
                    @click="
                        () => {
                            toggleFriend(true);
                        }
                    "
                    red
                    active
                >
                    Да
                </app-button>
                <app-button active @click="confirmRemoveModalOpened = false">
                    Нет
                </app-button>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { UsersService } from "~/client";
import { useAuthStore } from "~/stores/auth";
import { routesNames } from "@typed-router";
const authStore = useAuthStore();
const { $toast } = useNuxtApp();
const { id } = useRoute().params;
const user = ref(await UsersService.getUserUsersUserIdGet(id));
watch(
    () => authStore.logined,
    async (logined) => {
        if (logined) {
            user.value = await UsersService.getUserUsersUserIdGet(id);
        }
    }
);
useSeoMeta({
    title: `${user.value.name} | Профиль`,
});
const editUserModalOpened = ref(false);
const confirmRemoveModalOpened = ref(false);

const toggleFriend = async (remove_confirmed) => {
    try {
        if (!user.value.status.request_sent) {
            await UsersService.setFriendStatusUsersUserIdFriendStatusPost(
                id,
                true
            );
            user.value.status.request_sent = true;
            user.value.status.request_sent_by_me = true;
        } else if (
            user.value.status.request_sent &&
            user.value.status.request_sent_by_me &&
            !user.value.status.request_accepted
        ) {
            await UsersService.setFriendStatusUsersUserIdFriendStatusPost(
                id,
                false
            );
            user.value.status.request_sent = false;
            user.value.status.request_sent_by_me = false;
            user.value.status.request_accepted = false;
        } else if (user.value.status.request_accepted) {
            if (!remove_confirmed) {
                confirmRemoveModalOpened.value = true;
                return;
            }
            await UsersService.setFriendStatusUsersUserIdFriendStatusPost(
                id,
                false
            );
            user.value.status.request_sent = false;
            user.value.status.request_sent_by_me = false;
            user.value.status.request_accepted = false;
            confirmRemoveModalOpened.value = false;
        }
    } catch (error) {
        $toast.error(HandleOpenApiError(error).message);
    }
};
const acceptFriendRequest = async () => {
    await UsersService.setFriendStatusUsersUserIdFriendStatusPost(id, true);
    user.value.status.request_sent = true;
    user.value.status.request_sent_by_me = true;
    user.value.status.request_accepted = true;
};
const declineFriendRequest = async () => {
    await UsersService.setFriendStatusUsersUserIdFriendStatusPost(id, false);
    user.value.status.request_sent = false;
    user.value.status.request_sent_by_me = false;
    user.value.status.request_accepted = false;
};
const events = ref([]);
const canShowEvents = computed(() => {
    return (
        authStore.logined &&
        (!user.events_private ||
            user.status.request_accepted ||
            user.id === authStore.userData?.id)
    );
});
const page = ref(1);
const hasMore = ref(true);
const isLoading = ref(false);

const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data =
            await UsersService.getUserInterestedEventsUsersUserIdEventsGet(
                id,
                page.value
            );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                events.value = [];
            }
            hasMore.value = false;
            return;
        }
        events.value = [...events.value, ...data];
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};
if (canShowEvents.value) {
    onMounted(() => {
        useInfiniteScroll(
            document.querySelector(".default-layout__content"),
            (e) => loadMore(),
            {
                distance: 1000,
                canLoadMore: () => hasMore.value && !isLoading.value,
            }
        );
    });
}
</script>
<style lang="scss" scoped>
.user-page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 20px;

    .user-page-head {
        display: flex;
        align-items: center;
        gap: 20px;
        border: 1px solid $border-color;
        background-color: $secondary-bg;
        padding: 20px;
        border-radius: 20px;

        @include sm(true) {
            flex-direction: column;
            gap: 10px;
        }

        .avatar {
            width: 60px;
            height: 60px;
            border-radius: 50%;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);

            img {
                width: 100%;
                height: 100%;
                object-fit: cover;
            }

            .no-avatar {
                display: flex;
                justify-content: center;
                align-items: center;
                width: 100%;
                height: 100%;
                background-color: #333;
                color: white;
                font-size: 24px;
                border-radius: 50%;
            }
        }

        .user-info {
            flex: 1;
            display: flex;
            flex-direction: column;
            gap: 5px;

            .user-name {
                font-size: 18px;
                font-weight: bold;
            }

            .user-status {
                font-size: 12px;
                color: #aaa;
            }

            .user-location {
                font-size: 12px;
                color: #aaa;

                svg {
                    margin-right: 5px;
                }
            }
        }

        .friends-buttons {
            display: flex;
            gap: 10px;

            @include sm {
                margin-left: auto;
            }
            @include sm(true) {
                width: 100%;

                .friend-button {
                    flex: 1;
                }
            }
        }
    }
    &:has(.events:empty) {
        height: 100%;
    }
    .page-content {
        display: flex;
        flex-direction: column;
        gap: 10px;
        .events-title {
            font-size: 18px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .events {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 10px;
        }
        &:has(.events:empty) {
            align-items: center;
            justify-content: center;
            height: 100%;
        }
    }
}
</style>
