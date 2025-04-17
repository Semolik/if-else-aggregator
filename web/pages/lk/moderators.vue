<template>
    <app-form max-width="600px" headline="Модераторы сайта">
        <!-- Кнопка "Добавить пользователя" -->
        <app-button active @click="openInviteModal">
            Добавить пользователя
        </app-button>

        <!-- Список текущих модераторов -->
        <div v-if="moderators.length > 0" class="moderator-list">
            <div
                class="user-item"
                v-for="moderator in moderators"
                :key="moderator.id"
            >
                <UAvatar
                    :src="moderator.image"
                    :alt="moderator.name"
                    size="lg"
                />
                <div class="user-item-info">
                    <div class="name">{{ moderator.name }}</div>
                </div>
                <app-button
                    :outline="moderator.role === 'moderator'"
                    active
                    @click="toggleModerator(moderator)"
                >
                    {{
                        moderator.role === "moderator"
                            ? "Разжаловать"
                            : "Назначить администратором"
                    }}
                </app-button>
            </div>
        </div>
        <div v-else class="text-center text-gray-500">
            Список модераторов пуст
        </div>

        <!-- Модальное окно для поиска пользователей -->
        <UModal
            v-model:open="inviteFriendModalOpened"
            title="Поиск пользователей"
            :ui="{ content: contentInviteFriendClass }"
        >
            <template #body>
                <div class="flex flex-col gap-2">
                    <app-input
                        v-model="debouncedSearchQuery"
                        placeholder="Введите имя пользователя"
                    />
                    <div
                        class="flex flex-col gap-2"
                        :class="{ 'h-full': searchResults.length === 0 }"
                    >
                        <div
                            class="user-item"
                            v-for="user in searchResults"
                            :key="user.id"
                        >
                            <UAvatar
                                :src="user.image"
                                :alt="user.name"
                                size="lg"
                            />
                            <div class="user-item-info">
                                <div class="name">{{ user.name }}</div>
                            </div>
                            <app-button
                                :disabled="user.role === 'moderator'"
                                @click="addModerator(user)"
                                active
                            >
                                {{
                                    user.role === "moderator"
                                        ? "Уже модератор"
                                        : "Назначить"
                                }}
                            </app-button>
                        </div>

                        <div
                            v-if="searchResults.length === 0"
                            class="text-md text-gray-500 text-center h-full flex items-center justify-center"
                        >
                            Ничего не найдено
                        </div>
                    </div>
                </div>
            </template>
        </UModal>
    </app-form>
</template>

<script setup>
import { UsersService } from "~/client";

// Данные
const users = ref(await UsersService.getModeratorsUsersModeratorsGet());
const moderators = computed(() =>
    users.value.filter((u) => u.role === "moderator")
);
const inviteFriendModalOpened = ref(false);

// Поиск с дебаунсингом
const searchQuery = ref("");
const debouncedSearchQuery = refDebounced(searchQuery, 300);
const searchResults = ref([]);

watch(debouncedSearchQuery, async (query) => {
    if (query.trim() === "") {
        searchResults.value = [];
        return;
    }
    const results = await UsersService.searchUsers(query);
    searchResults.value = results.filter((user) => user.role !== "moderator");
});

// Функции
const openInviteModal = () => {
    inviteFriendModalOpened.value = true;
};

const addModerator = async (user) => {
    await UsersService.addModerator(user.id);
    const updatedUsers = await UsersService.getModeratorsUsersModeratorsGet();
    users.value = updatedUsers.map((u) =>
        u.id === user.id ? { ...u, role: "moderator" } : u
    );
};

const toggleModerator = async (moderator) => {
    if (moderator.role === "moderator") {
        // Разжаловать модератора
        await UsersService.removeModerator(moderator.id);
        const updatedUsers =
            await UsersService.getModeratorsUsersModeratorsGet();
        users.value = updatedUsers.map((u) =>
            u.id === moderator.id ? { ...u, role: "user" } : u
        );
    } else {
        // Назначить модератором
        await UsersService.addModerator(moderator.id);
        const updatedUsers =
            await UsersService.getModeratorsUsersModeratorsGet();
        users.value = updatedUsers.map((u) =>
            u.id === moderator.id ? { ...u, role: "moderator" } : u
        );
    }
};
</script>

<style scoped lang="scss">
.user-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 8px;
    border: 1px solid $text-color;
    border-radius: 8px;
    background-color: white;
    .user-item-info {
        display: flex;
        flex-grow: 1;
        .name {
            font-weight: bold;
        }
        .role {
            font-size: 0.875rem;
            color: #6b7280;
        }
    }
}
</style>
