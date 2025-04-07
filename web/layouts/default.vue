<template>
    <NuxtLoadingIndicator />
    <div class="default-layout">
        <Header />
        <div id="teleports"></div>
        <login-modal />
        <div class="default-layout__content">
            <slot />
        </div>
    </div>
</template>
<style lang="scss">
body {
    padding-top: 60px;
}
.default-layout {
    display: flex;
    flex-direction: column;
    height: 100%;
    max-width: 100%;
    overflow-y: auto;
    isolation: isolate;
    &__content {
        flex: 1;
        min-width: 0;
        max-height: 100%;
        width: 100%;
        max-width: 1250px;
        margin: 0 auto;
        z-index: 0;
    }
}
</style>
