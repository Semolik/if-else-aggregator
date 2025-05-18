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
                :active="formValid"
                style="min-height: 44px"
                v-if="show2FAButton"
                class="text-center"
                @click="
                    async () => {
                        await MfaCodeResend();
                        mfaModalOpen = true;
                    }
                "
            >
                <div class="flex flex-col">
                    Подтвердить вход
                    <div
                        :class="[
                            'text-xs w-full',
                            { 'text-gray-300': formValid },
                        ]"
                    >
                        (используя текущие логин и пароль)
                    </div>
                </div>
            </app-button>
            <app-button
                v-if="mode === LoginModalType.LOGIN"
                :active="formValid"
                style="min-height: 44px"
                outline
                active
                @click="openForgotPasswordModal"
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
                        :error="
                            !forgotPasswordEmail ||
                            !email_regex.test(forgotPasswordEmail)
                        "
                    />
                    <app-button
                        :active="
                            !!forgotPasswordEmail &&
                            email_regex.test(forgotPasswordEmail)
                        "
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
                    <div v-if="show2FAButton">
                        Если вы ранее подтверждали свою почту, на неё будет
                        отправлен код для входа.
                    </div>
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
                        @complete="
                            (is_complete) => {
                                if (!is_complete) {
                                    return;
                                }
                                MfaLogin();
                            }
                        "
                    />
                    <app-button
                        :active="resendCodeFormButtonActive"
                        :loading="loading"
                        with-loader
                        @click="MfaLogin"
                        style="min-height: 44px"
                    >
                        Подтвердить
                    </app-button>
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
const codeVerifier =
    localStorage.getItem("core_verifier") ||
    Math.random().toString(36).substring(2, 128) +
        Math.random().toString(36).substring(2, 128);
localStorage.setItem("core_verifier", codeVerifier);
const passwordIsValid = ref(false);
const runtimeConfig = useRuntimeConfig();
VKID.Config.init({
    app: runtimeConfig.public.vkAppId,
    redirectUrl: `${window.location.origin}/vk-auth`,

    codeVerifier: codeVerifier,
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
                AuthService.vkCallbackAuthVkCallbackPost({
                    code_verifier: codeVerifier,
                    ...Object.fromEntries(payload.entries()),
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
const show2FAButton = ref(false);
watch(
    () => mode,
    () => {
        show2FAButton.value = false;
    }
);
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
        let openApiError = HandleOpenApiError(error);
        if (mode === LoginModalType.LOGIN && openApiError.status === 403) {
            show2FAButton.value = true;
        }
        if (error) {
            $toast.error(openApiError.message);
        } else {
            emit("logined");
        }
    }
    loading.value = false;
};
const last_code = ref("");
const resendCodeFormButtonActive = computed(() => {
    return (
        !!last_code.value &&
        last_code.value !== code.value &&
        code.value.length == 6
    );
});
const MfaLogin = async () => {
    var error = await authStore.mfaLogin(
        login.value,
        password.value,
        parseInt(code.value)
    );
    if (error) {
        last_code.value = code.value;
        $toast.error(HandleOpenApiError(error).message);
        return;
    } else {
        emit("logined");
    }
};
const MfaCodeResend = async () => {
    try {
        await AuthService.requestMfaAuthRequestMfaPost(login.value);
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
        return;
    }
};
const openForgotPasswordModal = () => {
    forgotPasswordEmail.value = "";
    forgotPasswordModalOpen.value = true;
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
