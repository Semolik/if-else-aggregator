<template>
    <header>
        <city-select />
        <div class="header-left">
            <nuxt-link class="header_logo" href="/">
                IF-ELSE-AGGREGATOR
            </nuxt-link>
            <div
                class="city-selector"
                @click="appStateStore.selectCityModalOpen = true"
            >
                {{
                    appStateStore.selectedCity
                        ? appStateStore.selectedCity?.name
                        : "Город"
                }}
            </div>
        </div>
        <nav>
            <ul v-if="!authStore.logined">
                <li>
                    <div
                        class="link login"
                        @click="appStateStore.openLoginModal"
                    >
                        Войти
                    </div>
                </li>
                <li>
                    <div
                        class="blue link register"
                        @click="appStateStore.openRegisterModal"
                    >
                        Зарегистрироваться
                    </div>
                </li>
            </ul>
            <ul v-else>
                <div class="logined">
                    <div class="flex items-center gap-2">
                        <nuxt-link
                            class="userName"
                            :to="{ name: routesNames.lk.userProfile }"
                        >
                            <div class="name">
                                {{ authStore.userData?.name }}
                            </div>

                            <UAvatar
                                icon="material-symbols:person"
                                size="xl"
                                :src="authStore.userData?.image"
                                :ui="{
                                    root: 'cursor-pointer inline-flex items-center justify-center shrink-0 select-none overflow-hidden rounded-full align-middle bg-(--ui-bg-elevated)',
                                }"
                            />
                        </nuxt-link>
                        <div
                            :class="[
                                'notifications',
                                { 'has-notifications': hasUnreadNotifications },
                            ]"
                            id="notifications"
                            v-click-logined="toggleNotificationsOverlay"
                        >
                            <Icon name="material-symbols:notifications" />
                        </div>
                    </div>
                </div>
            </ul>
        </nav>
        <div class="bread-crumb-menu" @click.stop="toggleSidebar">
            <Icon name="ci:hamburger-lg" />
        </div>

        <div
            class="overlay"
            :class="{ active: isSidebarOpen }"
            @click="closeSidebar"
        ></div>

        <div class="sidebar" :class="{ active: isSidebarOpen }" id="sidebar">
            <div id="sidebar-content" class="sidebar-content"></div>
            <div class="default-sidebar-content">
                <app-button
                    active
                    @click="
                        () => {
                            isSidebarOpen = false;
                            selectCityModalOpen = true;
                        }
                    "
                >
                    {{
                        appStateStore.selectedCity
                            ? appStateStore.selectedCity.name
                            : "Выбрать город"
                    }}
                    <span class="city-selector">
                        <Icon name="ci:chevron-right" />
                    </span>
                </app-button>
                <template v-if="!authStore.logined">
                    <app-button
                        active
                        @click="
                            () => {
                                isSidebarOpen = false;
                                appStateStore.openLoginModal();
                            }
                        "
                    >
                        Войти в аккаунт
                    </app-button>
                    <app-button
                        active
                        @click="
                            () => {
                                isSidebarOpen = false;
                                appStateStore.openRegisterModal();
                            }
                        "
                    >
                        Зарегистрироваться
                    </app-button>
                </template>
                <template v-else>
                    <app-button
                        active
                        :to="{ name: routesNames.lk.userProfile }"
                    >
                        Профиль
                    </app-button>
                    <app-button
                        active
                        :to="{ name: routesNames.lk.userEvents }"
                    >
                        Избранные мероприятия
                    </app-button>
                    <app-button
                        active
                        :to="{ name: routesNames.lk.tagsFavorites }"
                    >
                        Избранные теги
                    </app-button>
                    <app-button
                        active
                        :to="{ name: routesNames.lk.userFriends }"
                    >
                        Друзья
                    </app-button>
                    <app-button
                        active
                        class="mt-auto"
                        @click="
                            () => {
                                isSidebarOpen = false;
                                authStore.logout();
                            }
                        "
                    >
                        Выйти из аккаунта
                    </app-button>
                </template>
            </div>
        </div>
    </header>

    <Teleport
        to="#notifications"
        :disabled="$viewport.isLessOrEquals('sm')"
        v-if="mounted && authStore.logined"
    >
        <div
            :class="[
                'notifications-overlay',
                { open: notificationsOverlayOpen },
                { active: notificationsShown },
            ]"
            ref="notificationsOverlay"
            @click.stop
        >
            <notification
                :notification="notification"
                v-for="notification in notifications"
                :key="notification.id"
            />
            <div v-if="notifications.length === 0" class="no-notifications">
                Нет уведомлений
            </div>
        </div>
    </Teleport>
</template>

<script setup>
import { routesNames } from "@typed-router";
import { useAppStateStore } from "~/stores/app-state";
import { useAuthStore } from "~/stores/auth";
import { NotificationsService } from "~/client";

const appStateStore = useAppStateStore();
const authStore = useAuthStore();
const { selectCityModalOpen } = storeToRefs(appStateStore);
const isSidebarOpen = ref(false);
const isSmScreen = ref(window.innerWidth < 640);
const notificationsOverlayOpen = ref(false);
const notificationsOverlay = ref(null);
const notificationsShown = ref(false);

window.addEventListener("resize", () => {
    isSmScreen.value = window.innerWidth < 640;
});

const toggleSidebar = () => {
    isSidebarOpen.value = !isSidebarOpen.value;
};
const toggleNotificationsOverlay = () => {
    if (notificationsOverlayOpen.value) {
        notificationsShown.value = false;
        setTimeout(() => {
            notificationsOverlayOpen.value = false;
        }, 200);
    } else {
        notificationsOverlayOpen.value = true;
        setTimeout(() => {
            notificationsShown.value = true;
        }, 0);
    }
};
onClickOutside(notificationsOverlay, (event) => {
    let notificationButton = document.getElementById("notifications");
    if (
        (notificationButton && notificationButton.contains(event.target)) ||
        notificationButton === event.target
    ) {
        return;
    }
    if (notificationsOverlayOpen.value) {
        toggleNotificationsOverlay();
    }
});

const closeSidebar = () => {
    isSidebarOpen.value = false;
};
const notifications = ref([]);
const { $router } = useNuxtApp();
$router.afterEach(() => {
    if (isSidebarOpen.value) {
        isSidebarOpen.value = false;
    }
});
const runtimeConfig = useRuntimeConfig();
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
    watch(
        () => authStore.logined,
        async (logined) => {
            if (logined) {
                if (!subscribed.value) {
                    const { close } = useWebSocket(
                        `${process.env.NODE_ENV === "development" ? "ws" : "wss"}://${runtimeConfig.public.apiBaseUrl}/notifications/ws`,
                        {
                            immediate: true,
                            autoReconnect: true,
                            onDisconnected: async () => {
                                await authStore.getUserData();
                                if (!authStore.logined) {
                                    close();
                                }
                            },
                            onMessage: (message, event) => {
                                const data = JSON.parse(event.data);
                                notifications.value.unshift(data);
                                hasUnreadNotifications.value = true;
                            },
                            heartbeat: true,
                        }
                    );

                    subscribed.value = true;
                }
            }
        },
        { immediate: true }
    );
});
const hasUnreadNotifications = ref(false);
const subscribed = ref(false);
watch(notificationsOverlayOpen, async (value) => {
    if (value && hasUnreadNotifications.value) {
        hasUnreadNotifications.value = false;
        notifications.value = notifications.value.map((notification) => {
            notification.is_read = true;
            return notification;
        });
        await NotificationsService.readAllNotificationsNotificationsReadAllPost();
    }
});
watch(
    () => authStore.logined,
    async (logined) => {
        if (logined) {
            notifications.value =
                await NotificationsService.getNotificationsNotificationsGet();
            hasUnreadNotifications.value = notifications.value.some(
                (notification) => !notification.is_read
            );
        }
    },
    { immediate: true }
);
</script>
<style lang="scss" scoped>
header {
    color: black;
    user-select: none;
    border-bottom: 1px solid $border-color;
    height: 60px;
    width: 100%;
    position: fixed;
    top: 0;
    z-index: 10;
    .bread-crumb-menu {
        display: none;
        position: absolute;
        right: 0;
        top: 0;
        height: 60px;
        width: 60px;
        line-height: 60px;
        text-align: center;
        font-size: 24px;
        color: black;
        left: 0;

        @include xl(true) {
            display: block;
            width: 100%;
            height: 60px;
            width: 60px;
            font-size: 20px;

            span {
                height: 22px;
                width: 22px;
            }
            @include flex-center;
        }

        @include sm(true) {
            display: block;
        }
    }
    .city-selector {
        background: $text-color;
        height: min-content;
        color: white;
        line-height: 20px;
        font-size: 14px;
        padding: 2px 10px;
        border-radius: 20px;
        cursor: pointer;
        @include xl(true) {
            display: none;
        }

        &:hover {
            background: $text-color-secondary;
        }
    }
    .header-left {
        display: flex;
        align-items: center;
        height: 100%;
        position: absolute;
        left: 0;
        top: 0;
        line-height: 60px;
        font-size: 16px;
        font-weight: 600;

        @include xl(true) {
            width: 100%;
            justify-content: center;
            font-size: 14px;
            padding-left: 0;
            padding-right: 0;
        }
    }

    .header_logo {
        font-size: 16px;
        font-weight: 600;
        color: black;
        text-decoration: none;
        padding-left: 20px;
        padding-right: 20px;
        line-height: 60px;
        height: 60px;
        display: inline-block;
        transition: color 0.1s;

        &:hover {
            color: #0066ff;
            text-decoration: none;
        }
        @include xl(true) {
            width: 100%;
            text-align: center;
            font-size: 14px;
        }
    }

    nav {
        display: inline-block;
        text-align: center;
        position: absolute;
        right: 14px;
        top: 0;
        height: 60px;

        ul {
            text-align: center;
            list-style: none;
            display: inline-flex;
            height: 100%;
            margin: 0;
            .logined {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 10px;
                .notifications {
                    height: 40px;
                    width: 40px;
                    position: relative;
                    background-color: var(--ui-bg-elevated);
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    cursor: pointer;
                    color: var(--ui-text-muted);
                    .iconify {
                        width: 20px;
                        height: 20px;
                    }

                    &.has-notifications {
                        &::after {
                            content: "";
                            position: absolute;
                            top: 0;
                            right: 0;
                            width: 10px;
                            height: 10px;
                            background-color: #36f;
                            border-radius: 50%;
                        }
                    }
                }
                .userName {
                    font-size: 14px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 10px;
                    max-width: 250px;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    white-space: nowrap;

                    @include md(true) {
                        max-width: 150px;
                    }

                    @include sm(true) {
                        .name {
                            display: none;
                        }
                    }
                }
            }

            li {
                list-style: none;
                font-size: 100%;
                height: 100%;
                position: relative;
                display: flex;
                align-items: center;
                justify-content: center;
                .divider {
                    background: $border-color;
                    display: block;
                    height: 60%;
                    width: 1px;
                    margin-left: 10px;
                    margin-right: 10px;
                    position: relative;
                    top: 20%;
                }
                .link {
                    align-items: center;
                    text-decoration: none;
                    position: relative;
                    transition: color 0.1s;
                    color: black;
                    display: inline-flex;
                    padding-left: 10px;
                    padding-right: 10px;
                    height: 60px;
                    cursor: pointer;
                    border-radius: 8px;
                    font-size: 14px;
                    padding: 0 12px;
                    height: 36px;
                    line-height: 36px;
                    text-align: center;
                    white-space: nowrap;
                    &.blue {
                        transition:
                            box-shadow 0.1s,
                            color 0.1s,
                            background 0.1s;
                        cursor: pointer;

                        background: #0066ff;
                        color: white;
                        box-shadow:
                            rgba(255, 255, 255, 0) 0 0 0 3px,
                            rgba(0, 102, 255, 0) 0 0 0 4px;

                        &:hover {
                            background: #005ce6;
                        }
                    }
                }
                @include sm(true) {
                    .register {
                        display: none;
                    }
                    .login {
                        background: $text-color;
                        color: white;
                    }
                }
            }
        }
    }
}
.overlay {
    display: none;
    position: fixed;
    top: 60;
    left: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0, 0, 0, 0.5);
    z-index: 999;

    @include md {
        &.active {
            display: block;
        }
    }
}
.notifications-overlay {
    position: absolute;
    z-index: 999;
    background-color: white;
    opacity: 0;
    visibility: hidden;
    transition: all 0.2s ease-in-out;
    opacity: 0;
    &.open {
        visibility: visible;
        right: 0;
        top: 60px;

        @include sm {
            display: flex;
        }
    }
    &.active {
        opacity: 1;
    }
    padding: 10px;
    gap: 5px;
    display: flex;
    overflow-y: auto;
    flex-direction: column;
    @include sm(true) {
        top: 60px;
        right: 100vw;
        width: 100%;
        height: calc(100vh - 60px);
    }
    @include sm {
        display: none;
        border-radius: 15px;
        top: calc(100% + 5px);
        right: 0;

        border: 1px solid $border-color;
        width: 400px;
        max-height: 50vh;
        box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
    }
}
.sidebar {
    position: fixed;
    top: 0px;
    left: -280px;
    width: 280px;
    height: 100%;
    background-color: #fff;
    transition:
        left 0.3s ease-in-out,
        transform 0.3s ease-in-out;
    z-index: 1000;

    @include md(true) {
        left: -100vw;
        width: 100vw;
        top: 60px;

        .default-sidebar-content {
            height: calc(100% - 60px);
        }
    }

    &.active {
        left: 0;
    }

    .sidebar-content {
        display: flex;
    }

    .default-sidebar-content {
        display: none;
    }

    .sidebar-content:empty + .default-sidebar-content {
        display: flex;
    }
}

.default-sidebar-content {
    padding: 20px;
    flex-direction: column;
    gap: 10px;
}
</style>
