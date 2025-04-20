<template>
    <div class="home-page-section">
        <nuxt-link class="section-name" :to="to" v-if="!noLink">
            <span>
                {{ name }}
            </span>
            <Icon name="material-symbols:arrow-forward-ios" />
        </nuxt-link>
        <div class="section-name" v-else>
            <span>
                {{ name }}
            </span>
        </div>
        <div class="section-content">
            <slot />
        </div>
    </div>
</template>
<script setup>
defineProps({
    name: {
        type: String,
        default: "",
    },
    to: {
        type: [String, Object],
        default: "",
    },
    noLink: {
        type: Boolean,
        default: false,
    },
});
</script>
<style lang="scss" scoped>
.home-page-section {
    display: flex;
    flex-direction: column;
    gap: 10px;

    width: 100%;

    .section-name {
        font-size: 25px;
        font-weight: bold;
        color: $text-color-secondary;
        text-decoration: none;
        cursor: pointer;

        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px;
        border-radius: 10px;
    }
    a.section-name:hover {
        background: $quaternary-bg;
    }
    .section-content {
        display: flex;
        flex-direction: column;
        gap: 10px;
    }
}
</style>
