<template>
    <div class="moderators-page">
        <div
            :class="['moderators-page-results', { empty: !allResults.length }]"
        >
            <app-button
                active
                @click="findUserModalOpen = true"
                v-if="authStore.isAdmin"
            >
                Создать нового модератора
            </app-button>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск по модераторам"
                type="text"
                height="50px"
            />
            <list
                :items="allResults"
                :on-item-click="(item) => showUser(item.id)"
            >
                <template #prepend="{ item }">
                    <UAvatar :src="item.image" :alt="item.name" size="lg" />
                </template>
            </list>
        </div>
        <UModal
            v-model:open="showUserModalOpen"
            @after:leave="() => (showedUser = null)"
            title="Информация о модераторе"
        >
            <template #body>
                <div class="flex flex-col gap-4">
                    <app-input
                        :model-value="showedUser?.name || ''"
                        disabled
                        label="Имя"
                        type="text"
                    />
                    <app-input
                        :model-value="showedUser?.email || ''"
                        disabled
                        label="Email"
                        type="text"
                    />
                    <app-button
                        :active="authStore?.userData?.id !== showedUser?.id"
                        @click="toggleDemoteUser"
                        v-if="
                            showedUser?.role !== UserRole.ADMIN &&
                            authStore.isAdmin
                        "
                    >
                        {{
                            showedUser?.role === UserRole.MODERATOR
                                ? "Разжаловать модератора"
                                : "Назначить модератором"
                        }}
                    </app-button>
                </div>
            </template>
        </UModal>
        <UModal
            v-model:open="findUserModalOpen"
            title="Создание нового модератора"
        >
            <template #body>
                <div class="flex flex-col gap-4">
                    <app-input
                        class="search-input"
                        v-model="searchUsersQuery"
                        placeholder="Поиск по пользователям"
                        type="text"
                        height="50px"
                    />

                    <div
                        :class="[
                            'flex flex-col gap-2',
                            { 'h-full': searchUsersResults.length === 0 },
                        ]"
                    >
                        <div
                            class="user-item"
                            v-for="user in searchUsersResults"
                            :key="user.id"
                            @click="
                                () => {
                                    findUserModalOpen = false;
                                    showUser(user.id);
                                }
                            "
                        >
                            <UAvatar
                                :src="user.image"
                                :alt="user.name"
                                size="lg"
                            />
                            <div class="user-item-info">
                                <div class="name">
                                    {{ user.name }}
                                </div>
                            </div>
                        </div>

                        <div
                            class="text-md text-gray-500 text-center h-full flex items-center justify-center"
                            v-if="searchUsersResults.length === 0"
                        >
                            Ничего не найдено
                        </div>
                    </div>
                </div>
            </template>
        </UModal>
    </div>
</template>

<script setup>
import {
    UsersService,
    CounterpartiesRequestsService,
    UserRole,
} from "@/client";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
const searchQuery = ref("");
const allResults = ref([]);
const searchUsersQuery = ref("");
const searchUsersResults = ref([]);
const { $toast } = useNuxtApp();
const showUserModalOpen = ref(false);
watch(
    searchQuery,
    async (value) => {
        allResults.value = await UsersService.getModeratorsUsersModeratorsGet(
            searchQuery.value
        );
    },
    {
        immediate: true,
    }
);
watch(
    searchUsersQuery,
    async (value) => {
        searchUsersResults.value = await UsersService.searchUsersUsersSearchGet(
            searchUsersQuery.value,
            1
        );
    },
    {
        immediate: true,
    }
);
const findUserModalOpen = ref(false);
const showedUser = ref(null);
const showUser = async (id) => {
    showedUser.value = await UsersService.getUserFullUsersUserIdFullGet(id);
    showUserModalOpen.value = true;
};
const toggleDemoteUser = async () => {
    if (showedUser.value.id === authStore.userData.id) {
        return;
    }
    const hasAcceptedRequest =
        await CounterpartiesRequestsService.hasAcceptedCounterpartiesCounterpartiesRequestsHasAcceptedCounterpartiesGet();
    const newRole =
        showedUser.value.role === UserRole.MODERATOR
            ? hasAcceptedRequest
                ? UserRole.ORGANIZER
                : UserRole.USER
            : UserRole.MODERATOR;
    try {
        await UsersService.updateUserUsersUserIdPut(showedUser.value.id, {
            ...showedUser.value,
            role: newRole,
        });
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
    }
    showedUser.value.role = newRole;
    if (newRole !== UserRole.MODERATOR) {
        allResults.value = allResults.value.filter(
            (user) => user.id !== showedUser.value.id
        );
    } else {
        allResults.value.push(showedUser.value);
    }
};
</script>
<style lang="scss" scoped>
.moderators-page {
    padding: 10px;
    gap: 20px;
    width: 100%;

    .moderators-page-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;

        &.empty {
            height: 100%;
        }

        .search-input {
            width: 100%;
        }
    }
}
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
}
</style>
