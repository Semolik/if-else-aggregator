<template>
    <div class="index-page">
        <city-select />
        <map-block />
        <client-only>
            <Teleport to="#teleports">
                <search />
            </Teleport>
        </client-only>
        <tags-popular />
        <tags-favorites v-if="authStore.logined" />
    </div>
</template>
<script setup>
import { useAppStateStore } from "~/stores/app-state";
import { useAuthStore } from "~/stores/auth";
const authStore = useAuthStore();
const appStateStore = useAppStateStore();
</script>
<style lang="scss" scoped>
.index-page {
    display: flex;
    flex-direction: column;
    padding: 10px;
    gap: 10px;
}
</style>
