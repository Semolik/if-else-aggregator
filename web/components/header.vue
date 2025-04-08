<template>
    <header>
        <nuxt-link class="header_logo" href="/"> IF-ELSE-AGGREGATOR </nuxt-link>
        <nav>
            <ul v-if="!authStore.logined">
                <li class="hide-logged">
                    <div class="link" @click="appStateStore.openLoginModal">
                        Войти
                    </div>
                </li>
                <li class="hide-logged">
                    <div
                        class="blue link"
                        @click="appStateStore.openRegisterModal"
                    >
                        Зарегистрироваться
                    </div>
                </li>
            </ul>
            <ul v-else>
                <div class="logined">
                    <NuxtLink :to="{ name: routesNames.lk.userProfile }">
                        <UAvatar
                            icon="material-symbols:image"
                            size="xl"
                            :src="authStore.userData?.image"
                            :ui="{
                                root: 'cursor-pointer inline-flex items-center justify-center shrink-0 select-none overflow-hidden rounded-full align-middle bg-(--ui-bg-elevated)',
                            }"
                        />
                    </NuxtLink>
                </div>
            </ul>
        </nav>
        <div class="bread-crumb-menu">
            <Icon name="ci:hamburger-lg" />
        </div>
    </header>
</template>
<script setup>
import { routesNames } from "@typed-router";

import { useAppStateStore } from "~/stores/app-state";
import { useAuthStore } from "~/stores/auth";
const appStateStore = useAppStateStore();
const authStore = useAuthStore();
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

        @include sm(true) {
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
        @include sm(true) {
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
            }
            li {
                list-style: none;
                font-size: 100%;
                height: 100%;
                position: relative;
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

                    &.blue {
                        transition:
                            box-shadow 0.1s,
                            color 0.1s,
                            background 0.1s;
                        cursor: pointer;
                        text-align: center;
                        white-space: nowrap;
                        border-radius: 8px;
                        font-size: 14px;
                        padding: 0 12px;
                        height: 36px;
                        line-height: 36px;
                        background: #0066ff;
                        color: white;
                        box-shadow:
                            rgba(255, 255, 255, 0) 0 0 0 3px,
                            rgba(0, 102, 255, 0) 0 0 0 4px;
                        margin-top: 13px;

                        &:hover {
                            background: #005ce6;
                        }
                    }
                }
                @include sm(true) {
                    display: none;
                }
            }
        }
    }
}
</style>
