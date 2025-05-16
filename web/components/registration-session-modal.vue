<template>
    <UModal v-model:open="sessionModalOppened" @after:leave="CloseModal"
        title="Регистрация на мероприятие">
        <template #body>
            <div class="">Вы уверены что хотите записаться на мероприятие "{{ event.name }}", которое состоится {{ date }}</div>
            <div class="flex w-full gap-2 pt-[10px]">
                <app-button @click="submitModal" class="w-full" active>Да</app-button>
                <app-button @click="sessionModalOppened=false" class="w-full" active>Нет</app-button>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { EventService,EventRegistrationStatus } from "~/client";

const sessionModalOppened = ref(false);
const props = defineProps({ 
    session: { type: Object },
    event:{type: Object}
 })
const emit = defineEmits(["update:session", "submit"])
const CloseModal = () => { emit('update:session', null) }
watch(()=>props.session,(value)=>{
    if(value){
        sessionModalOppened.value = true;
    }
})
const date = computed(() => {
    if (!props.session) {
        return "";
    }

    const startDate = new Date(props.session.start_date);

    // Форматируем дату как "19 мая"
    const dateFormatter = new Intl.DateTimeFormat('ru-RU', {
        day: '2-digit',
        month: 'long'
    });

    // Форматируем время как "21:18"
    const timeFormatter = new Intl.DateTimeFormat('ru-RU', {
        hour: '2-digit',
        minute: '2-digit'
    });

    const formattedDate = dateFormatter.format(startDate);
    const formattedTime = timeFormatter.format(startDate);

    return `${formattedDate} в ${formattedTime}`;
});
const submitModal = () =>{
    emit('submit',{...props.session,status: EventRegistrationStatus.PENDING});
    sessionModalOppened.value = false;

};

</script>
<style lang="scss" scoped>

</style>