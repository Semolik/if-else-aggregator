<template>
    <NuxtLoadingIndicator />
    <div class="default-layout">
        <Header />
        <login-modal />
        <div class="default-layout__content">
            <slot />
        </div>
    </div>
</template>
<style lang="scss">
.default-layout {
    display: flex;
    flex-direction: column;
    height: 100%;
    max-width: 100%;
    overflow-y: auto;
    isolation: isolate;
    &__content {
        padding-top: 60px;
        flex: 1;
        min-width: 0;
        max-height: 100%;
        width: 100%;
        max-width: 1250px;
        margin: 0 auto;
    }
}
</style>
