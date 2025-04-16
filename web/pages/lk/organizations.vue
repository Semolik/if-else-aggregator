<script setup>
import { routesNames } from "@typed-router";
provide("sections", [
    ...inject("sections"),
    {
        label: "Организации",
        to: { name: routesNames.lk.organizations.index },
    },
]);
</script>

<template>
    <NuxtPage />
</template>
