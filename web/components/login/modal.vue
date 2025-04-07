<script setup>
import { useAppStateStore, LoginModalType } from "~/stores/app-state";
import { storeToRefs } from "pinia";

const appStateStore = useAppStateStore();
const { loginModalOpen, loginModalMode } = storeToRefs(appStateStore);
</script>

<template>
    <UModal
        v-model:open="loginModalOpen"
        :title="
            loginModalMode == LoginModalType.LOGIN
                ? 'Войти в систему'
                : 'Зарегистрироваться'
        "
        class="login-modal"
        :ui="{
            body: 'flex-1 overflow-y-auto p-4 sm:p-4',
            overlay: 'fixed inset-0 bg-black/35',
        }"
    >
        <template #body>
            <login-form
                :mode="loginModalMode"
                @logined="appStateStore.closeModal"
            />
        </template>
    </UModal>
</template>

<style lang="scss">
.login-modal {
    max-width: 400px;
}
</style>
