<template>
    <div class="lk-page">
        <client-only>
            <Teleport to="#asidebar" v-if="mounted">
                <app-aside :blocks="blocks">
                    <template #bottom>
                        <div class="logout" @click="logout">
                            <Icon name="material-symbols:logout" />
                            <span> Выйти </span>
                        </div>
                    </template>
                </app-aside>
            </Teleport>
        </client-only>

        <NuxtPage />
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { CounterpartiesService, UserRole } from "~/client";
import { useAuthStore } from "~/stores/auth";
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});
definePageMeta({
    middleware: ["user"],
    layout: "lk",
});
const authStore = useAuthStore();
const logout = async () => {
    const router = useRouter();
    router.push("/").then(async () => {
        authStore.logout();
    });
};
provide("sections", []);
const acceptedOrganizations =
    await CounterpartiesService.getMyAcceptedCounterpartiesCounterpartiesMyAcceptedGet();
const blocks = computed(() => {
    var user_blocks = [
        {
            name: null,
            items: [
                {
                    name: "Профиль",
                    path: routesNames.lk.userProfile,
                    icon: "material-symbols:person",
                },
                {
                    name: "Изменить пароль",
                    path: routesNames.lk.userChangePassword,
                    icon: "material-symbols:lock-reset",
                },
                {
                    name: "Регистрации",
                    path: routesNames.lk.userEventsRegistrations,
                    icon: "material-symbols:event-note",
                },
                {
                    name: "Мероприятия",
                    path: routesNames.lk.userEvents,
                    icon: "material-symbols:favorite",
                },
                {
                    name: "Теги",
                    path: routesNames.lk.tagsFavorites,
                    icon: "material-symbols:bookmark",
                },
                {
                    name: "Подписки",
                    icon: "material-symbols:notifications-active",
                    path: routesNames.lk.subscriptions,
                },
                {
                    name: "Организаторы",
                    path: routesNames.lk.organizations.favorites,
                    icon: "material-symbols:star",
                },
                {
                    name: "Приглашения",
                    path: routesNames.lk.userEventsInvitations,
                    icon: "material-symbols:mail",
                },
                {
                    name: "Друзья",
                    path: routesNames.lk.userFriends,
                    icon: "material-symbols:person-add",
                },
            ],
        },
    ];
    if (authStore.isOrganizer) {
        var organizer_items = [];
        if (acceptedOrganizations.length > 0) {
            if (acceptedOrganizations.length == 1) {
                organizer_items.push({
                    name: "Мои мероприятия",
                    icon: "material-symbols:event-note",
                    path: routesNames.lk.events,
                    query: {
                        counterpartyId: acceptedOrganizations[0].id,
                    },
                });
                organizer_items.push({
                    name: "Статистика",
                    icon: "material-symbols:bar-chart-4-bars-rounded",
                    path: routesNames.lk.organizations.id.stats,
                    params: {
                        id: acceptedOrganizations[0].id,
                    },
                });
            } else {
                organizer_items.push({
                    name: "Мои мероприятия",
                    path: routesNames.lk.eventsSelectOrganization,
                    icon: "material-symbols:event-note",
                });
            }
        }
        organizer_items.push({
            name: "Организации",
            path: routesNames.lk.organizations.index,
            icon: "material-symbols:work",
        });
        user_blocks.push({
            name: "Кабинет организатора",
            items: organizer_items,
        });
    } else if (authStore.roleEqualOrHigher(UserRole.MODERATOR)) {
        user_blocks.push({
            name: "Кабинет администрирования",
            items: [
                {
                    name: "Cтатистика",
                    icon: "material-symbols:bar-chart-4-bars-rounded",
                    path: routesNames.lk.statistics,
                },
                {
                    name: "Сферы",
                    icon: "material-symbols:list",
                    path: routesNames.lk.categories,
                },
                {
                    name: "Аккредитация",
                    path: routesNames.lk.requests,
                    icon: "material-symbols:work",
                },
                {
                    name: "Теги",
                    path: routesNames.lk.tags,
                    icon: "material-symbols:tag",
                },
                {
                    name: "Модераторы",
                    path: routesNames.lk.moderators,
                    icon: "material-symbols:admin-panel-settings",
                },
            ],
        });
    }

    return user_blocks;
});
</script>
<style lang="scss" scoped>
.lk-page {
    display: flex;
    flex-direction: row;
    padding: 10px;
    min-height: 100%;
    width: 100%;

    &:has(.full-height) {
        height: 100%;
    }
}
.logout {
    margin-top: auto;
    display: flex;
    padding: 10px;
    text-decoration: none;
    align-items: center;
    gap: 10px;
    border-radius: 10px;
    color: $text-color;
    background-color: rgba(0, 0, 0, 0.05);
    cursor: pointer;

    &:hover {
        background-color: rgba(0, 0, 0, 0.1);
    }
}
</style>
