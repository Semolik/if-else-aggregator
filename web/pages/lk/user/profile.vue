<template>
    <app-form full-height>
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
        <app-input label="Email" white v-model="email" />
        <div class="flex flex-col gap-1">
            <span class="text-neutral-500 text-sm">
                Кто может видеть мероприятия на которые я иду
            </span>
        </div>
        <UTabs
            :items="eventsTabsItems"
            v-model="eventsPrivate"
            color="neutral"
        />
        <app-button :active="formChangedAndValid" @click="saveChanges">
            Сохранить
        </app-button>
    </app-form>
</template>
<script setup>
import { useAuthStore } from "~/stores/auth";
import { storeToRefs } from "pinia";
import { ref } from "vue";
import { UsersService } from "@/client";
useSeoMeta({
    title: "Профиль",
    description: "Профиль",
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
const authStore = useAuthStore();
const { userData } = storeToRefs(authStore);
const eventsPrivate = ref(userData.value.events_private ? "friends" : "all");
const name = ref(userData.value.name);
const email = ref(userData.value.email);
const blobImage = ref(null);
const imageFile = ref(userData.value.image);
const removeAvatarState = ref(false);

const isFormChanged = computed(() => {
    if (!userData.value) return false;
    return (
        blobImage.value !== null ||
        name.value !== userData.value.name ||
        email.value !== userData.value.email ||
        eventsPrivate.value !==
            (userData.value.events_private ? "friends" : "all") ||
        imageChanged.value
    );
});

const imageChanged = computed(() => {
    return blobImage.value || removeAvatarState.value;
});

const isFormValid = computed(() => {
    return name.value.trim() !== "" && email.value.trim() !== "";
});

const formChangedAndValid = computed(() => {
    return isFormChanged.value && isFormValid.value;
});

const saveChanges = async () => {
    if (!isFormChanged.value) return;
    if (!isFormValid.value) return;
    await authStore.updateProfile({
        name: name.value,
        email: email.value,
        events_private: eventsPrivate.value === "friends",
    });
    if (blobImage.value) {
        imageFile.value = await UsersService.updateUserImageUsersMeAvatarPut({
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
