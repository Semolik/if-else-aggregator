<template>
    <div class="index-page">
        <map-block />
        <client-only>
            <Teleport to="#teleports">
                <search />
            </Teleport>
        </client-only>
        <events-recommendations v-if="authStore.logined" />
        <events-popular v-else />
        <organizations-favorites-events-block v-if="authStore.logined" />
        <spheres-popular />

        <tags-popular />
    </div>
</template>
<script setup>
import { useAppStateStore } from "~/stores/app-state";
import { useAuthStore } from "~/stores/auth";
import { storeToRefs } from "pinia";
const authStore = useAuthStore();
const appStateStore = useAppStateStore();
const { selectCityModalOpen } = storeToRefs(appStateStore);
useSeoMeta({
    title: "Главная",
});
onMounted(() => {
    if (!appStateStore.city_id) {
        selectCityModalOpen.value = true;
    }
});
</script>
<style lang="scss" scoped>
.index-page {
    display: flex;
    flex-direction: column;
    padding: 10px;
    gap: 10px;
}
</style>
