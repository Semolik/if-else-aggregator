<template>
    <UBadge :color="statusData['color']" :class="{ 'view-mode': view }">
        {{ statusData["text"] }}
    </UBadge>
</template>
<script setup>
const { status, view } = defineProps({
    status: {
        type: [Boolean, null],
    },
    view: {
        type: Boolean,
        required: false,
    },
});
const getBadge = (status) => {
    if (status == false) {
        return { color: "error", text: "Отклонено" };
    } else if (status == true) {
        return { color: "success", text: "Принято" };
    } else {
        return { color: "warning", text: "На рассмотрении" };
    }
};
const statusData = computed(() => getBadge(status));
</script>
<style scoped>
.view-mode {
    display: flex;
    align-items: center;
    justify-content: center;
}
</style>
