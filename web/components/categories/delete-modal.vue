<template>
    <UModal
        v-model:open="value"
        title="Удалить категорию"
        :ui="{
            body: 'flex-1 overflow-y-auto p-4 sm:p-4',
            overlay: 'fixed inset-0 bg-black/35',
        }"
        ><template #body>
            <div class="flex flex-col gap-4">
                <div>
                    Вы уверены, что хотите удалить категорию? Это действие
                    необратимо.
                </div>
                <div class="grid gap-4 grid-cols-2">
                    <app-button red active @click="deleteCategory">
                        Да
                    </app-button>
                    <app-button active @click="value = false"> Нет </app-button>
                </div>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { CategoriesService } from "~/client";
const props = defineProps({
    modelValue: {
        type: Boolean,
        required: true,
    },
    categoryId: {
        type: String,
        required: true,
    },
});
const emit = defineEmits(["update:modelValue", "deleteCategory"]);
const value = computed({
    get: () => props.modelValue,
    set: (val) => emit("update:modelValue", val),
});
const deleteCategory = async () => {
    await CategoriesService.deleteCategoryCategoriesCategoryIdDelete(
        props.categoryId
    );
    emit("deleteCategory");
};
</script>
