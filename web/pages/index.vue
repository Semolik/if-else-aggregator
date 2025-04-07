<template>
    <div class="index-page">
        <map-block />
        <Teleport to="#teleports" v-if="mounted">
            <search />
        </Teleport>
        <app-button class="login-button" @click="appStateStore.openLoginModal">
            Открыть модальное окно входа
        </app-button>
        <app-button
            class="register-button"
            @click="appStateStore.openRegisterModal"
        >
            Открыть модальное окно регистрации
        </app-button>
    </div>
</template>
<script setup>
import { useAppStateStore, LoginModalType } from "~/stores/app-state";
import { storeToRefs } from "pinia";
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});
const appStateStore = useAppStateStore();
const { loginModalOpen, loginModalMode } = storeToRefs(appStateStore);
</script>
<style lang="scss" scoped>
.index-page {
    display: flex;
    flex-direction: column;
    padding: 10px;
}
</style>
