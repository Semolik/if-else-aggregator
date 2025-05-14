<template>
    <div class="expert-block" ref="expertBlock">
        <div class="icons-block gap-2 flex justify-end align-items-right">
            <div class="flex justify-center cursor-pointer items-center border rounded-2xl">
                <Icon name="material-symbols:chevron-left-rounded" @click="swiper.prev()">Назад</Icon>
            </div>
            <div class="flex justify-center cursor-pointer items-center  border rounded-2xl">
                <Icon name="i-material-symbols:chevron-right-rounded" @click="swiper.next()">Вперед</Icon>
            </div>
        </div>
        <swiper-container ref="containerRef" v-if="swiperWidth" :style="{width:swiperWidth}" :slidesPerView="$viewport.isGreaterThan('md')? 3 : 1">
            <swiper-slide v-for="(slide, idx) in slides" :key="idx">
                Слайд {{ idx + 1 }}
            </swiper-slide>
        </swiper-container>
    </div>
</template>
<script setup>
import { EventService } from "@/client";
const { event_id } = useRoute().params;
const expertBlock = ref(null);
const swiperWidth = ref(null);
onMounted(() => {
    swiperWidth.value = `${expertBlock.value.clientWidth}px`;
});
const containerRef = ref(null)
const slides = ref(Array.from({ length: 10 }))
const swiper = useSwiper(containerRef)
const event = await EventService.getEventEventsEventIdGet(event_id);
const experts = await EventService.getEventExpertsEventsEventIdExpertsGet(
    event_id
);

</script>
<style lang="scss" scoped>
.expert-block {
    display: flex;
    flex-wrap: wrap;
    justify-content: end;

    .iconify{
        width: 30px;
        height:30px;
    }
    swiper-slide {
        display: flex;
        justify-content: center;
        align-items: center;
        font-size: 18px;
        height: 20vh;
        font-size: 4rem;
        font-weight: bold;
        font-family: 'Roboto', sans-serif;
    }
}
</style>