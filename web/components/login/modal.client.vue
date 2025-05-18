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
            content: '!max-h-full',
        }"
    >
        <template #body>
            <login-form
                :mode="loginModalMode"
                @logined="appStateStore.closeModal"
            />
            <div class="flex gap-1 mt-2 w-full justify-center">
                <span
                    class="text-sm text-gray-500 text-center hover:text-gray-700 hover:underline cursor-pointer"
                    @click="
                        () => {
                            appStateStore.closeModal();
                            if (loginModalMode == LoginModalType.LOGIN) {
                                appStateStore.openRegisterModal();
                            } else {
                                appStateStore.openLoginModal();
                            }
                        }
                    "
                >
                    {{
                        loginModalMode == LoginModalType.LOGIN
                            ? "Нет аккаунта?"
                            : "Уже есть аккаунт?"
                    }}
                </span>
            </div>
        </template>
    </UModal>
</template>

<style lang="scss">
.login-modal {
    max-width: 400px;
}
</style>
