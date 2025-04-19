<template>
    <div class="spheres-page" ref="scrollContainer">
        <UBreadcrumb :items="sections" />
        <div class="head">
            <div class="name">Сферы</div>
        </div>
        <list
            :items="spheres"
            :link-builder="
                (item) => ({
                    name: routesNames.spheresSphereId,
                    params: { sphere_id: item.id },
                })
            "
        />
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { CategoriesService } from "~/client";
const spheres = ref(await CategoriesService.getCategoriesCategoriesGet());
useSeoMeta({
    title: `Сферы`,
});

const sections = computed(() => [
    { label: "Главная", to: { name: routesNames.index } },
    { label: "Cферы", to: { name: routesNames.spheres } },
]);
</script>
<style scoped lang="scss">
.spheres-page {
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
