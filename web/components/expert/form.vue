<template>
    <app-form full-height>
        <template #top>
            <UBreadcrumb :items="sections" class="hidden md:block" />
            <app-button
                :to="{
                    name: routesNames.lk.eventId.eventIdExperts,
                    params: { event_id },
                }"
                class="md:!hidden"
                active
            >
                Назад к списку экспертов
            </app-button>
        </template>
        <div class="flex align-center justify-center">
            <app-input-image
                :aspect-ratio="1"
                :image-url="imageUrl"
                @file="(file) => (blobImage = file)"
                borderRadius="50%"
                size="150px"
            />
        </div>
        <app-button active red v-if="imageUrl" @click="imageUrl = null">
            Удалить изображение
        </app-button>
        <app-input
            v-model="name"
            label="Имя эксперта"
            placeholder="Введите имя эксперта"
            required
            white
        />
        <app-input
            v-model="position"
            label="Должность эксперта"
            placeholder="Введите должность эксперта"
            white
            :validator="(value) => value.length > 0"
        />
        <app-input
            v-model="order"
            label="Порядок отображения"
            placeholder="Введите порядок отображения"
            type="number"
            white
            :validator="(value) => value.length > 0"
        />

        <app-button :active="buttonActive" @click="sendForm">
            Сохранить
        </app-button>
        <app-button
            v-if="expert_id"
            red
            active
            @click="removeModalActive = true"
        >
            Удалить
        </app-button>
        <UModal v-model:open="removeModalActive" title="Удалить эксперта">
            <template #body>
                <div class="flex gap-1 w-full">
                    <app-button active red @click="handleDelete" class="w-full">
                        Удалить
                    </app-button>
                    <app-button
                        active
                        @click="removeModalActive = false"
                        class="w-full"
                    >
                        Отмена
                    </app-button>
                </div>
            </template>
        </UModal>
    </app-form>
</template>
<script setup>
import { ExpertsService, EventService } from "~/client";
import { routesNames } from "@typed-router";
const { expert_id, event_id } = defineProps({
    expert_id: {
        type: String,
        required: false,
    },
    event_id: {
        type: String,
        required: false,
    },
});
const expert = ref(null);
if (expert_id) {
    expert.value =
        await ExpertsService.getEventExpertExpertsEventExpertIdGet(expert_id);
}
const { $toast } = useNuxtApp();

const sections = [
    ...inject("sections"),
    {
        label: "Эксперты",
        to: {
            name: routesNames.lk.eventId.eventIdExperts,
            params: { event_id },
        },
    },
];
const name = ref(expert.value ? expert.value.name : "");
const position = ref(expert.value ? expert.value.position : "");
const order = ref(expert.value ? expert.value.order : 0);
const imageUrl = ref(expert.value ? expert.value.image : "");
const blobImage = ref(null);
const orderError = ref(false);
const removeModalActive = ref(false);

const buttonActive = computed(() => {
    return (
        name.value.length > 0 &&
        !orderError.value &&
        position.value.length > 0 &&
        (expert_id
            ? name.value !== expert.value.name ||
              position.value !== expert.value.position ||
              order.value !== expert.value.order ||
              !!blobImage.value ||
              imageUrl.value !== expert.value.image
            : true)
    );
});

const sendForm = async () => {
    if (!buttonActive.value) {
        return;
    }
    try {
        if (expert_id) {
            if (
                imageUrl.value !== expert.value.image &&
                imageUrl.value === null
            ) {
                await ExpertsService.deleteEventExpertImageExpertsEventExpertIdImageDelete(
                    expert_id
                );
            }
            if (blobImage.value) {
                await ExpertsService.updateEventExpertImageExpertsEventExpertIdImagePut(
                    expert_id,
                    {
                        image: blobImage.value,
                    }
                );
            }

            expert.value =
                await ExpertsService.updateEventExpertExpertsEventExpertIdPut(
                    expert_id,
                    {
                        name: name.value,
                        position: position.value,
                        order: order.value,
                    }
                );
            imageUrl.value = expert.value.image;
            blobImage.value = null;
        } else {
            let createdExpert =
                await EventService.createEventExpertEventsEventIdExpertsPost(
                    event_id,
                    {
                        name: name.value,
                        position: position.value,
                        order: order.value,
                        image: blobImage.value,
                    }
                );
            const router = useRouter();
            await router.push({
                name: routesNames.lk.eventId.eventIdExpertsExpertId,
                params: { event_id, expert_id: createdExpert.id },
            });
        }
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
    }
};

const handleDelete = async () => {
    removeModalActive.value = false;
    try {
        await ExpertsService.deleteEventExpertExpertsEventExpertIdDelete(
            expert_id
        );
        const router = useRouter();
        await router.push({
            name: routesNames.lk.eventId.eventIdExperts,
            params: { event_id },
        });
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
    }
};
</script>
