<template>
    <UModal
        v-model:open="value"
        :title="isSphere ? 'Удалить сферу' : 'Удалить категорию'"
    >
        <template #body>
            <div class="flex flex-col gap-4">
                <div>
                    Вы уверены, что хотите удалить
                    {{ isSphere ? "сферу?" : "категорию?" }}
                    Это действие необратимо и удалит все связанные с ней
                    {{
                        isSphere
                            ? "данные, в том числе вложенные категории и"
                            : ""
                    }}
                    мероприятия.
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
    isSphere: {
        type: Boolean,
        default: false,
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
