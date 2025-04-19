<template>
    <div class="sphere-page" ref="scrollContainer">
        <UBreadcrumb :items="sections" />
        <div class="head">
            <div class="name">
                Сфера
                {{ sphere.name }}
            </div>
        </div>

        <div class="description" v-if="sphere.description">
            {{ sphere.description }}
        </div>
        <list
            :items="sphere.subcategories"
            :link-builder="
                (item) => ({
                    name: routesNames.categoriesCategoryId,
                    params: { category_id: item.id },
                })
            "
        />
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { CategoriesService } from "~/client";
const { sphere_id } = useRoute().params;
const sphere = ref(
    await CategoriesService.getCategoryCategoriesCategoryIdGet(sphere_id)
);
useSeoMeta({
    title: `${sphere.value.name} | Сферы`,
});

const sections = computed(() => [
    { label: "Главная", to: { name: routesNames.index } },
    { label: "Cферы", to: { name: routesNames.spheres } },
    {
        label: sphere.value.name,
        to: {
            name: routesNames.spheresSphereId,
            params: { sphere_id },
        },
    },
]);
</script>
<style scoped lang="scss">
.sphere-page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    width: 100%;

    .head {
        display: flex;
        justify-content: space-between;
        gap: 5px;

        .name {
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }
    }
    .description {
        font-size: 16px;
        color: $text-color-secondary;
        margin-top: 10px;
    }
}
</style>
