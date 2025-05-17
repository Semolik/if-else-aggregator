<template>
    <UModal
        v-model:open="userModalOpened"
        :ui="{ content: contentInviteFriendClass }"
        title="Пригласить друга"
    >
        <template #body>
            <div
                :class="[
                    'flex flex-col gap-2',
                    { 'h-full': searchUsers.length === 0 },
                ]"
            >
                <app-input v-model="searchUserName" placeholder="Введите имя" />
                <div
                    class="flex flex-col gap-2 h-full max-h-[500px]"
                    ref="scrollContainer"
                    v-auto-animate
                >
                    <div
                        :to="{
                            name: routesNames.usersId,
                            params: { id: user.id },
                        }"
                        class="user-item"
                        v-for="user in searchUsers"
                        :key="user.id"
                    >
                        <UAvatar :src="user.image" :alt="user.name" size="lg" />
                        <div class="user-item-info">
                            <div class="name">
                                {{ user.name }}
                            </div>
                        </div>
                        <div
                            v-if="!user.is_registered"
                            :class="[
                                'invite-button',
                                { invited: user.invitation_id },
                            ]"
                            @click="() => toggleInviteFriend(user)"
                        >
                            {{
                                user.invitation_id ? "Приглашен" : "Пригласить"
                            }}
                        </div>
                        <div v-else class="invite-button invited">
                            Зарегистрирован
                        </div>
                    </div>

                    <div
                        class="text-md text-gray-500 text-center h-full flex items-center justify-center"
                        v-if="searchUsers.length === 0"
                    >
                        Ничего не найдено
                    </div>
                </div>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { routesNames } from "@typed-router";
import {
    UsersService,
    EventInvitationsService,
    EventsSessionsService,
} from "~/client";
const appConfig = useAppConfig();
const modalUi = appConfig.ui;
const contentInviteFriendClass =
    modalUi.modal.variants.fullscreen.false.content + " h-full !max-h-[500px]";
const props = defineProps({
    open: {
        type: Boolean,
    },
    sessionId: {
        type: String,
        required: true,
    },
});
const emits = defineEmits(["update:open"]);
const userModalOpened = computed({
    get: () => props.open,
    set: (value) => emits("update:open", value),
});
const scrollContainer = ref(null);
const searchUserName = ref("");
const searchUsers = ref([]);
const hasMore = ref(true);
const isLoading = ref(false);
const page = ref(1);
const resetedState = ref(false);
const toggleInviteFriend = async (user) => {
    if (user.invitation_id) {
        await EventInvitationsService.deleteEventInvitationEventsInvitationsEventInvitationIdDelete(
            user.invitation_id
        );
        var invitation_id = null;
    } else {
        let invitation =
            await EventsSessionsService.createEventInvitationEventsSessionsSessionIdInvitationsPost(
                props.sessionId,
                user.id
            );
        var invitation_id = invitation.id;
    }
    searchUsers.value = searchUsers.value.map((u) => {
        if (u.id === user.id) {
            u.invitation_id = invitation_id;
        }
        return u;
    });
};
const loadMore = async (replace) => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data =
            await UsersService.getFriendsSessionStatusUsersFriendsSessionStatusSessionIdGet(
                props.sessionId,
                searchUserName.value,
                page.value
            );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                searchUsers.value = [];
            }
            hasMore.value = false;
            return;
        }
        if (replace) {
            searchUsers.value = data;
        } else {
            searchUsers.value = [...searchUsers.value, ...data];
        }
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};
let resetScroll = false;

onMounted(() => {
    resetScroll = useInfiniteScroll(
        scrollContainer,
        (e) => {
            if (resetedState.value) {
                resetedState.value = false;
                loadMore(true);
            } else {
                loadMore(false);
            }
        },
        {
            distance: 1000,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    ).reset;
});

watch(searchUserName, (newValue) => {
    page.value = 1;
    hasMore.value = true;
    resetedState.value = true;
    resetScroll();
});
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
        white-space: nowrap;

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
</style>
