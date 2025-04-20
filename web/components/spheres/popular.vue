<template>
    <HomePageSection name="Cферы" :to="{ name: routesNames.spheres }">
        <list
            group
            :items="Spheres"
            item-color="aliceblue"
            :linkBuilder="
                (sphere) => ({
                    name: routesNames.spheresSphereId,
                    params: { sphere_id: sphere.id },
                })
            "
        />
    </HomePageSection>
</template>
<script setup>
import { CategoriesService } from "@/client";
import { routesNames } from "@typed-router";
const Spheres = await CategoriesService.getCategoriesCategoriesGet();
</script>
