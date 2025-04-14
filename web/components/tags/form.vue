<template>
    <app-form
        full-height
        :headline="tagId ? `Редактировать тег ${tag.name}` : 'Создать тег'"
    >
        <app-input
            v-model="name"
            label="Название тега"
            white
            ref="nameInput"
            :validator="(value) => value.length > 0"
            @validationState="(state) => (nameIsValid = state)"
        />
        <div class="info" v-if="tagId">
            <div class="info-block">
                <div class="info-label">Количество мероприятий с тегом</div>
                <div class="info-value">
                    {{ tag.events_count }}
                </div>
            </div>
            <div class="info-block">
                <div class="info-label">В избранном у пользователей</div>
                <div class="info-value">
                    {{ tag.events_count }}
                </div>
            </div>
        </div>
        <app-button red v-if="tagId" active @click="deleteTagModalOpen = true">
            Удалить тег
        </app-button>

        <app-button :active="buttonActive" @click="save">
            Сохранить
        </app-button>
        <UModal
            v-model:open="deleteTagModalOpen"
            title="Удалить тег"
            :ui="{
                body: 'flex-1 overflow-y-auto p-4 sm:p-4',
                overlay: 'fixed inset-0 bg-black/35',
            }"
            ><template #body>
                <div class="flex flex-col gap-4">
                    <div>
                        Вы уверены, что хотите удалить тег? Это действие
                        необратимо.
                    </div>
                    <div class="grid gap-4 grid-cols-2">
                        <app-button red active @click="deleteCategory">
                            Да
                        </app-button>
                        <app-button active @click="deleteTagModalOpen = false">
                            Нет
                        </app-button>
                    </div>
                </div>
            </template>
        </UModal>
    </app-form>
</template>
<script setup>
import { TagsService } from "~/client";
import { routesNames } from "@typed-router";
const { tagId } = defineProps({
    tagId: {
        type: String,
        required: true,
    },
});
const name = ref("");
const nameIsValid = ref(false);
const tag = ref(null);
if (tagId) {
    tag.value = await TagsService.getTagByIdTagsTagIdGet(tagId);
    name.value = tag.value.name;
}
const deleteTagModalOpen = ref(false);
const { $toast } = useNuxtApp();
const nameInput = ref(null);
watch(name, async (value) => {
    if (nameInput.value) {
        try {
            const foundTag =
                await TagsService.getTagByNameTagsTagByNameGet(value);
            if (foundTag.id !== tagId) {
                nameInput.value.setValidationError(true);
                nameIsValid.value = false;
                $toast.error("Тег с таким именем уже существует");
            } else {
                nameInput.value.setValidationError(false);
                nameIsValid.value = true;
            }
        } catch (e) {
            nameInput.value.setValidationError(false);
        }
    }
});

const buttonActive = computed(() => {
    return nameIsValid.value && (tagId ? tag.value.name !== name.value : true);
});
const save = async () => {
    if (!buttonActive.value) {
        return;
    }
    if (tagId) {
        tag.value = await TagsService.updateTagTagsTagIdPut(tagId, {
            name: name.value,
        });
    } else {
        await TagsService.createTagTagsPost({ name: name.value });
        const router = useRouter();
        router.push({
            name: routesNames.lk.tags,
        });
    }
};
const deleteCategory = async () => {
    await TagsService.deleteTagTagsTagIdDelete(tagId);
    const router = useRouter();
    router.push({
        name: routesNames.lk.tags,
    });
};
</script>
<style lang="scss" scoped>
.info {
    display: flex;
    flex-direction: column;
    gap: 10px;

    .info-block {
        display: flex;
        gap: 5px;
        background: $quaternary-bg;
        padding: 20px;
        border-radius: 10px;
        width: 100%;
        justify-content: space-between;
        .info-label {
            font-weight: 500;
        }
    }
}
</style>
