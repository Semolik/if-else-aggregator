<template>
    <div
        :class="[
            'expert-block',
            { '!hidden': mounted && experts.length === 0 },
        ]"
        ref="expertBlock"
    >
        <div class="icons-block">
            <div class="section-title">Эксперты</div>
            <template v-if="!hideButtons">
                <div
                    class="flex justify-center cursor-pointer items-center border rounded-2xl"
                >
                    <Icon
                        name="material-symbols:chevron-left-rounded"
                        @click="swiper.prev()"
                        >Назад</Icon
                    >
                </div>
                <div
                    class="flex justify-center cursor-pointer items-center border rounded-2xl ml-1"
                >
                    <Icon
                        name="i-material-symbols:chevron-right-rounded"
                        @click="swiper.next()"
                        >Вперед</Icon
                    >
                </div>
            </template>
        </div>
        <swiper-container
            ref="containerRef"
            class="flex gap-2 pt-[10px] cursor-pointer"
            v-if="swiperWidth"
            :style="{ width: swiperWidth }"
        >
            <swiper-slide
                v-for="(expert, idx) in experts"
                :key="idx"
                @click="
                    () => {
                        selectedExpertModalOpen = true;
                        selectedExpert = expert;
                    }
                "
            >
                <div :class="['relative', { 'no-image': !expert.image }]">
                    <img
                        class="rounded-3xl aspect-square object-cover w-[170px] h-[170px]"
                        :src="expert.image"
                        v-if="expert.image"
                    />
                    <div
                        class="icon rounded-3xl aspect-square w-[170px] h-[170px]"
                        v-else
                    >
                        <Icon name="material-symbols:person-outline" />
                    </div>
                    <div class="expert-name">
                        {{ expert.name }}
                    </div>
                    <div class="expert-position">
                        {{ expert.position }}
                    </div>
                </div>
            </swiper-slide>
        </swiper-container>
        <UModal
            v-model:open="selectedExpertModalOpen"
            :ui="{ content: contentModalClass }"
            title="Эксперт"
        >
            <template #body v-if="selectedExpert">
                <div class="flex flex-col gap-2">
                    <img
                        class="rounded-xl aspect-square object-cover w-full"
                        :src="selectedExpert.image"
                        v-if="selectedExpert.image"
                    />
                    <div class="flex flex-col">
                        <div class="text-sm">Имя</div>
                        <div class="text-lg font-bold">
                            {{ selectedExpert.name }}
                        </div>
                    </div>
                    <div class="flex flex-col">
                        <div class="text-sm">Должность</div>
                        <div class="text-md font-semibold">
                            {{ selectedExpert.position }}
                        </div>
                    </div>
                </div>
            </template>
        </UModal>
    </div>
</template>
<script setup>
import { EventService } from "@/client";
const { event_id } = useRoute().params;
const expertBlock = ref(null);
const swiperWidth = ref(null);
const containerRef = ref(null);
const hideButtons = ref(false);
const swiper = useSwiper(containerRef, {
    slidesPerView: "auto",
    spaceBetween: 10,
});
const appConfig = useAppConfig();
const modalUi = appConfig.ui;
const contentModalClass =
    modalUi.modal.variants.fullscreen.false.content + " max-w-[300px] p-1";
const selectedExpert = ref(null);
const selectedExpertModalOpen = ref(false);
const experts =
    await EventService.getEventExpertsEventsEventIdExpertsGet(event_id);
const mounted = ref(false);
onMounted(() => {
    swiperWidth.value = `${expertBlock.value.clientWidth}px`;
    nextTick(() => {
        hideButtons.value = 170 * experts.length < swiper.instance.value.size;
    });
    mounted.value = true;
});
</script>
<style lang="scss" scoped>
.icon {
    display: flex;
    justify-content: center;
    align-items: center;
    background-color: #f0f0f0;
    font-size: 100px;
}
.no-image .user-image {
    background-color: #f0f0f0;
}
.expert-block {
    display: flex;
    width: 100%;
    flex-wrap: wrap;

    .expert-name,
    .expert-position {
        width: 170px;
        text-align: center;
        font-size: 14px;
        white-space: nowrap;
        overflow-x: hidden;
        text-overflow: ellipsis;
        &.expert-name {
            font-size: 16px;
            font-weight: bold;
        }
    }

    .icons-block {
        display: flex;
        justify-content: space-between;
        width: 100%;
        margin-inline: 10px;

        &.left {
            left: 10px;
        }
        &.right {
            right: 10px;
        }
    }
    .iconify {
        width: 30px;
        height: 30px;
    }
    .section-title {
        font-size: 20px;
        font-weight: bold;
        margin-right: auto;
        color: #333;
        @include md(true) {
            font-size: 24px;
            line-height: 28px;
        }
    }

    swiper-slide {
        display: flex;
        justify-content: center;
        align-items: center;
        font-size: 18px;
        width: 170px !important;
        max-width: 170px;

        &:last-child {
            margin-right: 10px;
        }
        @include md(true) {
            &:last-child {
                margin-right: 20px;
            }
        }
        &:first-child {
            margin-left: 10px;
        }
    }
}
</style>
