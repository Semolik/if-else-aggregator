<template>
    <app-form full-height>
        {{ category }}
    </app-form>
</template>
<script setup>
import { CategoriesService } from "~/client";
const { categoryId } = defineProps({
    categoryId: {
        type: String,
        required: true,
    },
});
const category = ref(
    await CategoriesService.getCategoryCategoriesCategoryIdGet(categoryId)
);
</script>
