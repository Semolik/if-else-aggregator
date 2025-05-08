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
        <template v-if="mode === LoginModalType.REGISTRATION">
            <app-input
                :label="
                    passwordRepeat && !passwordsMatch
                        ? 'Повторите пароль (пароли не совпадают)'
                        : 'Повторите пароль'
                "
                v-model="passwordRepeat"
                type="password"
                placeholder="Пароль"
            />
            <password-strength
                :password="password"
                v-model:password-is-valid="passwordIsValid"
            />
            <div class="role-selector">
                <div class="label">Выберите роль:</div>
                <UTabs
                    color="neutral"
                    :content="false"
                    :items="items"
                    class="w-full"
                    v-model="role"
                />
            </div>
        </template>

        <div class="flex flex-col gap-2">
            <app-button
                :active="formValid"
                @click="handleSubmit"
                style="min-height: 44px"
            >
                {{
                    mode === LoginModalType.LOGIN
                        ? "Войти"
                        : "Зарегистрироваться"
                }}
            </app-button>
            <app-button
                v-if="mode === LoginModalType.LOGIN"
                :active="formValid"
                style="min-height: 44px"
                outline
                active
            >
                Забыли пароль?
            </app-button>
            <div ref="social"></div>
        </div>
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
const passwordIsValid = ref(false);
VKID.Config.init({
    app: 53531856,
    redirectUrl: "https://aggregator.semolik.ru/vk-auth",

    codeVerifier: coreVerifer, // Random code verifier string
    scope: "email phone vkid.personal_info", // Список прав доступа, которые нужны приложению.
});

const oAuth = new VKID.OAuthList();
const authStore = useAuthStore();
const { emit } = defineEmits(["logined"]);
const social = ref(null);
watch(social, (newValue) => {
    if (newValue) {
        oAuth
            .render({
                container: social.value,
                oauthList: ["vkid", "ok_ru", "mail_ru"],
            })
            .on(VKID.WidgetEvents.ERROR, vkidOnError)
            .on(VKID.OAuthListInternalEvents.LOGIN_SUCCESS, function (payload) {
                fetch("/api/auth/vk/callback", {
                    method: "POST",
                    credentials: "include",
                    headers: {
                        "Content-Type": "application/json",
                        "X-Requested-With": "XMLHttpRequest",
                    },
                    body: JSON.stringify({
                        code_verifier: coreVerifer,
                        ...payload,
                    }),
                })
                    .then(async (response) => {
                        await authStore.getUserData();
                    })
                    .finally(() => {
                        const router = useRouter();
                        router.push("/");
                    });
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
            passwordsMatch.value &&
            passwordIsValid.value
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
