<template>
    <div class="login-modal__body">
        <app-input
            v-model="name"
            type="text"
            placeholder="Введите имя"
            label="Имя"
            v-if="mode === LoginModalType.REGISTRATION"
        />
        <app-input
            v-model="login"
            type="text"
            placeholder="Введите email"
            :label="
                !login.length || emailValid
                    ? 'Email'
                    : 'Email (некорректный email)'
            "
        />
        <app-input
            label="Пароль"
            v-model="password"
            type="password"
            placeholder="Пароль"
        />
        <app-input
            :label="
                passwordRepeat && !passwordsMatch
                    ? 'Повторите пароль (пароли не совпадают)'
                    : 'Повторите пароль'
            "
            v-model="passwordRepeat"
            type="password"
            placeholder="Пароль"
            v-if="mode === LoginModalType.REGISTRATION"
        />
        <div class="role-selector" v-if="mode === LoginModalType.REGISTRATION">
            <div class="label">Выберите роль:</div>
            <UTabs
                color="neutral"
                :content="false"
                :items="items"
                class="w-full"
                v-model="role"
            />
        </div>
        <app-button
            :active="formValid"
            @click="handleSubmit"
            style="min-height: 44px"
        >
            {{ mode === LoginModalType.LOGIN ? "Войти" : "Зарегистрироваться" }}
        </app-button>
        <div ref="social"></div>
    </div>
</template>
<script setup>
import * as VKID from "@vkid/sdk";
import { LoginModalType } from "~/stores/app-state";
import { useAuthStore } from "~/stores/auth";
import { UserRole } from "@/client";
const { $toast } = useNuxtApp();
const coreVerifer =
    localStorage.getItem("core_verifier") ||
    Math.random().toString(36).substring(2, 128) +
        Math.random().toString(36).substring(2, 128);
localStorage.setItem("core_verifier", coreVerifer);
VKID.Config.init({
    app: 53531856,
    redirectUrl: "https://aggregator.semolik.ru/vk-auth",

    codeVerifier: coreVerifer, // Random code verifier string
    scope: "email phone vkid.personal_info", // Список прав доступа, которые нужны приложению.
});

const oneTap = new VKID.OneTap();
const authStore = useAuthStore();
const { emit } = defineEmits(["logined"]);
const social = ref(null);
watch(social, (newValue) => {
    if (newValue) {
        oneTap
            .render({
                container: social.value,
                scheme: VKID.Scheme.LIGHT,
                lang: VKID.Languages.RUS,
                buttonText:
                    mode === LoginModalType.REGISTRATION
                        ? "Зарегистрироваться"
                        : "Войти",
            })
            .on(VKID.WidgetEvents.ERROR, (e) => {
                console.log(e);
            });
    }
});

const { mode } = defineProps({
    mode: {
        type: String,
        default: LoginModalType.LOGIN,
    },
});
const role = ref(UserRole.USER);
const items = ref([
    {
        label: "Пользователь",
        value: UserRole.USER,
    },
    {
        label: "Организатор",
        value: UserRole.ORGANIZER,
    },
]);
const login = ref("");
const name = ref("");
const password = ref("");
const passwordRepeat = ref("");
const passwordsMatch = computed(() => password.value === passwordRepeat.value);
const email_regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const emailValid = computed(() => {
    return email_regex.test(login.value);
});
const formValid = computed(() => {
    if (mode === LoginModalType.LOGIN) {
        return login.value.length > 0 && password.value.length > 0;
    } else {
        return (
            login.value.length > 0 &&
            emailValid.value &&
            password.value.length > 0 &&
            name.value.length > 0 &&
            passwordRepeat.value.length > 0 &&
            passwordsMatch.value
        );
    }
});
const handleSubmit = async () => {
    if (!formValid.value) {
        return;
    }
    var error =
        mode === LoginModalType.LOGIN
            ? await authStore.login(login.value, password.value)
            : await authStore.registerRequest(
                  login.value,
                  password.value,
                  name.value,
                  role.value
              );
    if (error) {
        $toast.error(HandleOpenApiError(error).message);
        return;
    } else {
        emit("logined");
    }
};
</script>
<style lang="scss" scoped>
.login-modal__body {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    .role-selector {
        display: flex;
        flex-direction: column;
        gap: 3px;
        .label {
            font-size: 14px;
            color: $text-color;
            text-decoration: none;
            margin-left: 3px;
        }
    }
}
</style>
