<template>
    <app-form
        full-height
        :headline="
            categoryId
                ? `Редактировать категорию ${category.name}`
                : 'Создать категорию'
        "
    >
        <app-input
            v-model="name"
            label="Название категории"
            white
            :validator="(value) => value.length > 0"
            @validationState="(state) => (nameIsValid = state)"
        />
        <app-input
            v-model="description"
            label="Описание категории"
            white
            type="textarea"
            rows="5"
        />
        <div class="app-form__label">Родительская категория</div>
        <USelect v-model="parent_id" :items="items" color="neutral" />
        <app-button :active="buttonActive" @click="save">
            Сохранить
        </app-button>
        <app-button
            red
            v-if="categoryId"
            active
            @click="deleteCategoryModalOpen = true"
        >
            Удалить категорию
        </app-button>
        <CategoriesDeleteModal
            v-model="deleteCategoryModalOpen"
            :category-id="categoryId"
            @deleteCategory="onDelete"
        />
    </app-form>
</template>
<script setup>
import { CategoriesService } from "~/client";
import { routesNames } from "@typed-router";
const { categoryId, parentId } = defineProps({
    categoryId: {
        type: String,
        required: true,
    },
    parentId: {
        type: String,
        required: false,
    },
});
const onDelete = () => {
    const router = useRouter();
    router.push(
        parentId
            ? {
                  name: routesNames.lk.categoriesId,
                  params: {
                      id: parentId,
                  },
              }
            : {
                  name: routesNames.lk.categories,
              }
    );
};
const deleteCategoryModalOpen = ref(false);
const category = ref(
    categoryId
        ? await CategoriesService.getCategoryCategoriesCategoryIdGet(categoryId)
        : null
);
const rootCategories = ref(
    (await CategoriesService.getCategoriesCategoriesGet(null, null)).filter(
        (category) => category.id !== categoryId
    )
);
const items = [
    {
        value: null,
        label: "Корневая категория",
    },
    ...rootCategories.value.map((category) => ({
        value: category.id,
        label: category.name,
    })),
];
const nameIsValid = ref(!!categoryId);
const name = ref(category.value?.name || "");
const description = ref(category.value?.description || "");
const parent_id = ref(category.value?.parent_id || parentId || null);

const buttonActive = computed(() => {
    return (
        nameIsValid.value &&
        (category.value
            ? category.value.name !== name.value ||
              category.value.description !== description.value ||
              category.value.parent_id !== parent_id.value
            : true)
    );
});
const save = async () => {
    if (!buttonActive.value) {
        return;
    }
    if (categoryId) {
        category.value =
            await CategoriesService.updateCategoryCategoriesCategoryIdPut(
                categoryId,
                {
                    name: name.value,
                    description: description.value,
                    parent_id: parent_id.value,
                }
            );
    } else {
        const createdCategory =
            await CategoriesService.createCategoryCategoriesPost({
                name: name.value,
                description: description.value,
                parent_id: parent_id.value,
            });
        const router = useRouter();
        router.push({
            name: parent_id.value
                ? routesNames.lk.categoriesIdEdit
                : routesNames.lk.categoriesId,
            params: {
                id: createdCategory.id,
            },
        });
    }
};
</script>
<style scoped>
.app-form__label {
    font-size: 14px;
    color: rgb(0, 0, 0);
    text-decoration: none;
    margin-bottom: -5px;
    margin-left: 3px;
}
</style>
