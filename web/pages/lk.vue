<template>
    <div class="lk-page">
        <Teleport to="#asidebar" v-if="mounted">
            <app-aside :blocks="blocks" />
        </Teleport>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});

const blocks = [
    {
        name: "Мои мероприятия",
        items: [
            {
                name: "Профиль",
                path: routesNames.lk.profile,
                icon: "material-symbols:person",
            },
        ],
    },
];
</script>
