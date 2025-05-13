<template>
    <div class="session">
        <div class="time-range">
            {{ getSessionTimeRange(session) }}
        </div>
        <UAvatarGroup :max="3" class="cursor-pointer mt-auto">
            <UAvatar
                v-for="friend in session.friends"
                :key="friend.id"
                :src="friend.image"
                :alt="friend.name"
            />
        </UAvatarGroup>
    </div>
</template>
<script setup>
const { session } = defineProps({
    session: {
        type: Object,
        required: true,
    },
});
</script>
<style scoped lang="scss">
.session {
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
    .time-range {
        margin-right: auto;
    }
}
</style>
