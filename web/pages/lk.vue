<template>
    <div class="lk-page">
        <client-only>
            <Teleport to="#asidebar" v-if="mounted">
                <app-aside :blocks="blocks">
                    <template #bottom>
                        <div class="aside-block mt-auto">
                            <div class="items">
                                <div
                                    class="aside-item bg-gray-100 hover:bg-gray-200 cursor-pointer"
                                    @click="logout"
                                >
                                    <Icon name="material-symbols:logout" />
                                    <span> Выйти </span>
                                </div>
                            </div>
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
import { UserRole } from "~/client";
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
                    name: "Мероприятия",
                    path: routesNames.lk.userEvents,
                    icon: "material-symbols:event-note",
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
        if (authStore.userData.has_accepted_counterparties) {
            organizer_items.push({
                name: "Мои мероприятия",
                path: routesNames.lk.organizerEvents,
                icon: "material-symbols:event-note",
            });
        }
        organizer_items.push({
            name: "Организации",
            path: routesNames.lk.organizerOrganizations,
            icon: "material-symbols:work",
        });
        user_blocks.push({
            name: "Кабинет организатора",
            items: organizer_items,
        });
    } else if (authStore.isUser) {
        user_blocks.push({
            name: null,
            items: [
                {
                    name: "Стать организатором",
                    icon: "material-symbols:person-add",
                },
            ],
        });
    } else if (authStore.roleEqualOrHigher(UserRole.MODERATOR)) {
        user_blocks.push({
            name: "Кабинет администрирования",
            items: [
                {
                    name: "Аккредитация",
                    path: routesNames.lk.requests,
                    icon: "material-symbols:work",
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
}
</style>
