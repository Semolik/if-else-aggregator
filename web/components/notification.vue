<template>
    <div class="notification">
        <div class="text" v-html="notification.text" />
    </div>
</template>
<script setup>
const { notification } = defineProps({
    notification: {
        type: Object,
        required: true,
    },
});
const displayDate = computed(() => {
    const date = new Date(notification.created_at);
    return date.toLocaleDateString("ru-RU", {
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
    });
});
</script>
<style>
.notification a {
    color: #36f;
    text-decoration: underline;
}
</style>
<style scoped lang="scss">
.notification {
    width: 100%;
    border-radius: 5px;
    border: 1px solid $border-color;
    padding: 5px;
    text-align: left;
    .date {
        text-align: right;
        font-size: 12px;
        color: $text-color-secondary;
    }
}
</style>
