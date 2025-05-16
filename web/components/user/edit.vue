<template>
    <div class="flex flex-col gap-2">
        <div class="flex align-center justify-center">
            <app-input-image
                :aspect-ratio="1"
                :image-url="imageFile"
                @file="(file) => (blobImage = file)"
                borderRadius="50%"
                size="150px"
            />
        </div>
        <app-button
            red
            @click="removeAvatarState = true"
            v-if="imageFile"
            active
        >
            Удалить аватар
        </app-button>
        <app-input label="Отображаемое имя" white v-model="name" />
        <app-input
            label="Email"
            white
            v-model="email"
            :validator="validateEmail"
        />

        <app-input label="Телефон" white v-model="phone" />

        <span
            class="text-neutral-700 text-sm text-center mt-2"
            v-if="use2fa && !emailVerified"
        >
            Двухфакторная аутентификация активируется только после подтверждения
            email
        </span>

        <span
            class="text-neutral-700 text-sm text-center mt-2"
            v-else-if="!emailVerified"
        >
            Подтвердите email, чтобы активировать двухфакторную аутентификацию
        </span>

        <USwitch
            v-model="use2fa"
            label="Двухфакторная аутентификация"
            color="neutral"
            class="mb-2"
            :disabled="!emailVerified"
        />
        <div class="flex flex-col gap-1">
            <span class="text-neutral-500 text-sm">
                Кто может видеть мероприятия на которые
                {{ userId ? "подписан пользователь" : "вы подписаны" }}:
            </span>
        </div>

        <UTabs
            :items="eventsTabsItems"
            v-model="eventsPrivate"
            color="neutral"
        />

        <app-button
            :active="email === userData.email"
            v-if="!emailVerified"
            @click="sendEmail"
        >
            Подтвердить email
        </app-button>

        <app-button :active="formChangedAndValid" @click="saveChanges">
            Сохранить
        </app-button>
    </div>
</template>
<script setup>
import { useAuthStore } from "~/stores/auth";
import { storeToRefs } from "pinia";
import { UsersService, AuthService } from "@/client";
const authStore = useAuthStore();
const emits = defineEmits(["updateUserData"]);
const { userId } = defineProps({
    userId: {
        type: String,
        required: false,
        default: null,
    },
});
const eventsTabsItems = [
    {
        label: "Все",
        value: "all",
    },
    {
        label: "Друзья",
        value: "friends",
    },
];
const userData = ref(null);
if (userId) {
    userData.value = await UsersService.getUserFullUsersUserIdFullGet(userId);
} else {
    const { userData: localUserData } = storeToRefs(authStore);
    userData.value = localUserData.value;
}
const emailVerified = ref(userData.value.is_verified);
const validateEmail = (email) => {
    if (!email) return false;
    const re = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return re.test(email);
};
const emailIsValid = computed(() => {
    return validateEmail(email.value);
});
const eventsPrivate = ref(userData.value.events_private ? "friends" : "all");
const name = ref(userData.value.name);
const email = ref(userData.value.email || "");
const phone = ref(userData.value.phone);
const blobImage = ref(null);
const imageFile = ref(userData.value.image);
const removeAvatarState = ref(false);
watch(removeAvatarState, (newValue) => {
    if (newValue) {
        imageFile.value = null;
    }
});
const use2fa = ref(userData.value.use_2fa);
const imageChanged = computed(() => {
    return blobImage.value || removeAvatarState.value;
});

const isFormChanged = computed(() => {
    if (!userData.value) return false;
    return (
        blobImage.value !== null ||
        name.value !== userData.value.name ||
        email.value !== (userData.value.email || "") ||
        phone.value !== userData.value.phone ||
        eventsPrivate.value !==
            (userData.value.events_private ? "friends" : "all") ||
        imageChanged.value ||
        use2fa.value !== userData.value.use_2fa
    );
});

const isFormValid = computed(() => {
    return name.value.trim() !== "" && email.value?.trim() !== "";
});

const formChangedAndValid = computed(() => {
    return isFormChanged.value && isFormValid.value && emailIsValid.value;
});

const saveChanges = async () => {
    if (!isFormChanged.value) return;
    if (!isFormValid.value) return;
    let oldEmail = userData.value.email;

    if (userId) {
        userData.value = await UsersService.updateUserUsersUserIdPut(userId, {
            ...userData.value,
            name: name.value,
            email: email.value,
            phone: phone.value,
            events_private: eventsPrivate.value === "friends",
            use_2fa: use2fa.value,
        });
        if (blobImage.value) {
            imageFile.value =
                await UsersService.updateUserImageUsersUserIdAvatarPut(userId, {
                    userPicture: blobImage.value,
                });
            blobImage.value = null;
        }
        if (removeAvatarState.value) {
            await UsersService.deleteUserImageUsersUserIdAvatarDelete(userId);
            removeAvatarState.value = false;
            imageFile.value = null;
        }
    } else {
        let error = await authStore.updateProfile({
            name: name.value,
            email: email.value,
            phone: phone.value,
            events_private: eventsPrivate.value === "friends",
            use_2fa: use2fa.value,
        });
        if (error) {
            $toast.error(HandleOpenApiError(error).message);
            return;
        }
        email.value = email.value.trim();
        if (blobImage.value) {
            imageFile.value =
                await UsersService.updateUserImageUsersMeAvatarPut({
                    userPicture: blobImage.value,
                });
            blobImage.value = null;
        }
        if (removeAvatarState.value) {
            await UsersService.deleteUserImageUsersMeAvatarDelete();
            removeAvatarState.value = false;
            imageFile.value = null;
        }
        await authStore.getUserData();
        userData.value = authStore.userData;
    }
    emits("updateUserData", userData.value);
    if (oldEmail !== email.value) {
        await AuthService.verifyRequestTokenAuthRequestVerifyTokenPost({
            email: userData.value.email,
        });
        $toast.success("Запрос на подтверждение email отправлен");
    }

    emailVerified.value = userData.value.is_verified;
    use2fa.value = userData.value.use_2fa;
    removeAvatarState.value = false;
};
const { $toast } = useNuxtApp();
const sendEmail = async () => {
    await AuthService.verifyRequestTokenAuthRequestVerifyTokenPost({
        email: userData.value.email,
    });
    $toast.success("Письмо с подтверждением отправлено на почту");
};
</script>
<style lang="scss" scoped>
.avatar-container {
    display: flex;
    justify-content: center;
}
.avatar {
    border: 1px solid $border-color;
}
</style>
