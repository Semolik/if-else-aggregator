<template>
    <div class="index-page">
        <map-block />
        <client-only>
            <Teleport to="#teleports">
                <search />
            </Teleport>
        </client-only>
        <app-button class="login-button" @click="appStateStore.openLoginModal">
            Открыть модальное окно входа
        </app-button>
        <app-button
            class="register-button"
            @click="appStateStore.openRegisterModal"
        >
            Открыть модальное окно регистрации
        </app-button>
    </div>
</template>
<script setup>
import { useAppStateStore } from "~/stores/app-state";

const appStateStore = useAppStateStore();
</script>
<style lang="scss" scoped>
.index-page {
    display: flex;
    flex-direction: column;
    padding: 10px;
}
</style>
