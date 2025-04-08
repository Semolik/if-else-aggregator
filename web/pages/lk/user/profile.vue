<template>
    <app-form>
        <div class="avatar-container">
            <UAvatar
                :src="tempImageUrl || imageFile"
                icon="material-symbols:image"
                :ui="{ root: 'size-30 text-2xl avatar' }"
            />
        </div>
        <app-button active for="open-file" as="label">
            Изменить аватар
        </app-button>
        <input
            id="open-file"
            type="file"
            class="hidden"
            accept="image/*"
            @change="handleImageUpload"
        />
        <app-button red @click="removeAvatar" active v-if="imageFile">
            Удалить аватар
        </app-button>
        <app-input label="Отображаемое имя" white v-model="name" />
        <app-input label="Email" white v-model="email" />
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

const authStore = useAuthStore();
const { userData } = storeToRefs(authStore);
const name = ref(userData.value.name);
const email = ref(userData.value.email);
const tempImageUrl = ref(null);
const imageFile = ref(userData.value.image);
const removeAvatarState = ref(false);
function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    imageFile.value = file;
    if (tempImageUrl.value) {
        URL.revokeObjectURL(tempImageUrl.value);
    }
    tempImageUrl.value = URL.createObjectURL(file);
}

function removeAvatar() {
    if (tempImageUrl.value) {
        URL.revokeObjectURL(tempImageUrl.value);
    }
    tempImageUrl.value = null;
    imageFile.value = null;
    removeAvatarState.value = true;
}
const isFormChanged = computed(() => {
    return (
        name.value !== userData.value.name ||
        email.value !== userData.value.email ||
        imageChanged.value
    );
});

const imageChanged = computed(() => {
    return (
        tempImageUrl.value !== null ||
        (imageFile.value !== userData.value.image &&
            imageFile.value !== null) ||
        removeAvatarState.value
    );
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
    });
    if (imageFile.value) {
        imageFile.value = await UsersService.updateUserImageUsersMeAvatarPut({
            userPicture: imageFile.value,
        });
        tempImageUrl.value = null;
    }
    if (removeAvatarState.value) {
        await UsersService.deleteUserImageUsersMeAvatarDelete();
        removeAvatarState.value = false;
    }
    await authStore.getUserData();
};
onBeforeUnmount(() => {
    if (tempImageUrl.value) {
        URL.revokeObjectURL(tempImageUrl.value);
    }
});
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
