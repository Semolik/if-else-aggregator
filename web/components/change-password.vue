<template>
    <app-form full-height headline="Изменение пароля">
        <app-input
            label="Новый пароль"
            white
            v-model="newPassword"
            type="password"
        />

        <app-input
            label="Подтверждение пароля"
            white
            v-model="confirmPassword"
            type="password"
        />
        <password-strength
            :password="newPassword"
            v-model:password-is-valid="passwordIsValid"
        />
        <app-button :active="formChangedAndValid" @click="saveChanges">
            Сохранить
        </app-button>
    </app-form>
</template>
<script setup>
import { useAuthStore } from "~/stores/auth";
import { AuthService } from "@/client";
import { useAppStateStore, LoginModalType } from "~/stores/app-state";
const authStore = useAuthStore();
const appStateStore = useAppStateStore();
const { token } = defineProps({
    token: {
        type: String,
        required: false,
        default: null,
    },
});
const passwordIsValid = ref(false);

const newPassword = ref("");
const confirmPassword = ref("");

const isFormValid = computed(() => {
    return newPassword.value === confirmPassword.value;
});

const formChangedAndValid = computed(() => {
    return passwordIsValid.value && isFormValid.value;
});

const saveChanges = async () => {
    if (!formChangedAndValid.value) return;
    if (token) {
        await AuthService.resetResetPasswordAuthResetPasswordPost({
            token,
            password: newPassword.value,
        });
        newPassword.value = "";
        confirmPassword.value = "";
        const router = useRouter();
        router.push("/").then(() => {
            appStateStore.loginModalOpen = true;
            appStateStore.loginModalType = LoginModalType.LOGIN;
        });
    } else {
        await authStore.updateProfile({
            password: newPassword.value || null,
        });
        newPassword.value = "";
        confirmPassword.value = "";
    }
};
</script>
