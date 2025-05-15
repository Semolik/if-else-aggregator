<template>
    <UModal :open="!!session" @update:open="(value)=>{if(!value) emit('update:session', null)}" title="Регистрация на мероприятие">
        <template #body>
            dasdas
        </template>
    </UModal>
</template>
<script setup>
const props = defineProps({ session: { type: Boolean } })
const emit = defineEmits(["update:session"])

</script>
<style lang="scss" scoped></style>