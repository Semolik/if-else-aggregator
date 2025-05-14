<template>
    <div class="login-modal__body">
        <app-input
            v-model="name"
            type="text"
            placeholder="Введите имя"
            white
            label="Имя"
            v-if="mode === LoginModalType.REGISTRATION"
        />
        <app-input
            v-model="login"
            type="text"
            placeholder="Введите email"
            white
            :label="
                !login.length || emailValid
                    ? 'Email'
                    : 'Email (некорректный email)'
            "
        />
        <app-input
            label="Пароль"
            v-model="password"
            white
            type="password"
            placeholder="Пароль"
        />
        <template v-if="mode === LoginModalType.REGISTRATION">
            <app-input
                white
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
                :loading="loading"
                with-loader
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
                @click="forgotPasswordModalOpen = true"
            >
                Забыли пароль?
            </app-button>
            <div ref="social"></div>
        </div>
        <UModal v-model:open="forgotPasswordModalOpen" title="Забыли пароль?">
            <template #body>
                <div class="flex flex-col gap-2">
                    <app-input
                        v-model="forgotPasswordEmail"
                        type="text"
                        placeholder="Введите email"
                        label="Email"
                    />
                    <app-button
                        :active="login.length > 0"
                        @click="forgotPasswordRequest"
                        style="min-height: 44px"
                    >
                        Отправить
                    </app-button>
                </div>
            </template>
        </UModal>
        <UModal
            v-model:open="mfaModalOpen"
            title="Двухфакторная аутентификация"
            :close-on-click-outside="false"
        >
            <template #body>
                <div class="flex flex-col gap-2">
                    <code-input
                        :fields="6"
                        :fieldWidth="53"
                        :fieldHeight="53"
                        :required="true"
                        @change="
                            (new_val) => {
                                code = new_val;
                            }
                        "
                        @complete="MfaLogin"
                    />
                    <app-button
                        style="min-height: 44px"
                        active
                        @click="MfaCodeResend"
                    >
                        Запросить код ещё раз
                    </app-button>
                </div>
            </template>
        </UModal>
    </div>
</template>
<script setup>
import * as VKID from "@vkid/sdk";
import { LoginModalType } from "~/stores/app-state";
import { useAuthStore } from "~/stores/auth";
import { UserRole, AuthService } from "@/client";
const { mode } = defineProps({
    mode: {
        type: String,
        default: LoginModalType.LOGIN,
    },
});
const { $toast } = useNuxtApp();
const coreVerifer =
    localStorage.getItem("core_verifier") ||
    Math.random().toString(36).substring(2, 128) +
        Math.random().toString(36).substring(2, 128);
localStorage.setItem("core_verifier", coreVerifer);
const passwordIsValid = ref(false);
VKID.Config.init({
    app: 53531856,
    // redirectUrl: "https://aggregator.semolik.ru/vk-auth",
    redirectUrl: `${window.location.origin}/vk-auth`,

    codeVerifier: coreVerifer, // Random code verifier string
    scope: "email phone vkid.personal_info", // Список прав доступа, которые нужны приложению.
});
const forgotPasswordModalOpen = ref(false);
const oAuth = new VKID.OAuthList();
const authStore = useAuthStore();
const emit = defineEmits(["logined"]);
const code = ref("");

const social = ref(null);
watch(social, (newValue) => {
    if (newValue) {
        oAuth
            .render({
                container: social.value,
                oauthList: ["vkid", "ok_ru", "mail_ru"],
            })
            .on(VKID.WidgetEvents.ERROR, () => {
                $toast.error("Ошибка авторизации");
            })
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
                        if (router.currentRoute.value.name === "login") {
                            router.push("/");
                        }
                    });
            });
    }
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
const forgotPasswordEmail = ref("");
const forgotPasswordRequest = async () => {
    if (!forgotPasswordEmail.value) {
        return;
    }
    await AuthService.resetForgotPasswordAuthForgotPasswordPost({
        email: forgotPasswordEmail.value,
    });
    $toast.success("Письмо с инструкциями отправлено на почту");
    forgotPasswordModalOpen.value = false;
    login.value = "";
    password.value = "";
    passwordRepeat.value = "";
};
const mfaModalOpen = ref(false);
const loading = ref(false);
const handleSubmit = async () => {
    if (!formValid.value) {
        return;
    }
    loading.value = true;
    var error =
        mode === LoginModalType.LOGIN
            ? await authStore.login(login.value, password.value)
            : await authStore.registerRequest(
                  login.value,
                  password.value,
                  name.value,
                  role.value
              );
    if (
        mode === LoginModalType.LOGIN &&
        error?.body?.detail?.error == "MFA_REQUIRED"
    ) {
        mfaModalOpen.value = true;
    } else {
        if (error) {
            $toast.error(HandleOpenApiError(error).message);
        } else {
            emit("logined");
        }
    }
    loading.value = false;
};
const MfaLogin = async () => {
    var error = await authStore.mfaLogin(
        login.value,
        password.value,
        parseInt(code.value)
    );
    if (error) {
        $toast.error(HandleOpenApiError(error).message);
        return;
    } else {
        emit("logined");
    }
};
const MfaCodeResend = async () => {
    try {
        await AuthService.requestMfaAuthRequestMfaPost({
            username: login.value,
            password: password.value,
        });
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
        return;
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
