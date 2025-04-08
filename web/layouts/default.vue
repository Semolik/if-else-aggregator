<template>
    <NuxtLoadingIndicator />
    <login-modal />
    <div class="default-layout">
        <Header />
        <div id="asidebar"></div>
        <div id="teleports"></div>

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

    // Apply grid when asidebar has elements
    &:has(#asidebar:not(:empty)) {
        display: grid;
        grid-template-columns: min-content 1fr;
        &:has(#teleports:empty) {
            #asidebar {
                grid-column: 1;
                grid-row: 1;
                min-width: min-content;
                height: 100%;
            }

            .default-layout__content {
                grid-column: 2;
                grid-row: 1;
            }

            #teleports {
                display: none;
            }
        }
    }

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
