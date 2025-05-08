<template>
    <page-block title="Frienda - сброс пароля" max-width="400px">
        <div class="reset-password-content">
            <div class="info">Пароль должен содержать не менее 8 символов</div>
            <UInput
                v-model="password"
                placeholder="Пароль"
                type="password"
                size="lg"
            />
            <UInput
                v-model="passwordRepeat"
                placeholder="Повторите пароль"
                type="password"
                size="lg"
            />
            <password-strength
                :password="password"
                v-model:password-is-valid="passwordIsValid"
            />
            <UButton
                size="lg"
                :disabled="!passwordCorrect"
                @click="resetPassword"
            >
                Сбросить пароль
            </UButton>
            <div class="result" v-if="loading">
                <Icon name="svg-spinners:180-ring" />
            </div>
        </div>
    </page-block>
</template>
<script setup>
const {
    query: { token },
} = useRoute();

const password = ref("");
const passwordRepeat = ref("");
const passwordIsValid = ref(false);
const passwordCorrect = computed(
    () =>
        password.value.length >= 8 &&
        password.value === passwordRepeat.value &&
        passwordIsValid.value
);
const { $toast } = useNuxtApp();
const resetPassword = async () => {
    if (!passwordCorrect.value || loading.value) return;

    const { error } = await useFetch(`/api/auth/reset-password`, {
        method: "POST",
        body: { token, password },
    });
    if (error.value) {
        $toast.error("Ошибка при сбросе пароля");
    } else {
        $toast.success("Пароль успешно сброшен");
    }
};
</script>
<style lang="scss">
.reset-password-content {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 10px;

    .result {
        position: absolute;
        inset: 0;
        border-radius: 15px;
        background-color: hsl(0, 0%, 95%);
        z-index: 5;
        display: flex;
        justify-content: center;
        align-items: center;
        text-align: center;
    }
}
</style>
