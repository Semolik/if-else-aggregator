<template>
    <UModal v-model:open="selectedSessionModalOpened">
        <template #title v-if="session">
            Друзья
            {{ session.is_passed ? "ходившие" : "идущие" }} на мероприятие
            <br />
            <b>{{ event.name }}</b>
            <template v-if="event.periodic">
                в {{ selectedSessionTitle }}
            </template>
        </template>
        <template #body v-if="session">
            <div class="flex flex-col gap-2">
                <nuxt-link
                    class="user"
                    v-for="user in session.friends"
                    :key="user.id"
                    :to="{
                        name: routesNames.usersId,
                        params: { id: user.id },
                    }"
                    @click="
                        {
                            selectedSessionModalOpened = false;
                        }
                    "
                >
                    <UAvatar :src="user.image" :alt="user.name" size="lg" />
                    <div class="name">
                        {{ user.name }}
                    </div>
                </nuxt-link>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { routesNames } from "@typed-router";

const props = defineProps({
    open: {
        type: Boolean,
        default: false,
    },
    session: {
        type: Object,
        required: true,
    },
    event: {
        type: Object,
        required: true,
    },
});
const emit = defineEmits(["update:open"]);
const selectedSessionModalOpened = computed({
    get: () => props.open,
    set: (value) => emit("update:open", value),
});
const selectedSessionTitle = computed(() => {
    if (!props.session) return "";
    return getSessionTimeRange(props.session);
});
</script>
<style scoped lang="scss">
.user {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px;
    border-radius: 10px;
    border: 1px solid $tertiary-bg;

    cursor: pointer;

    &:hover {
        border-color: $text-color;
    }
}
</style>
