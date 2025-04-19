<template>
    <div class="event-page">
        <div class="event-block">
            <div class="event-image-detail">
                <img :src="event.detail_image" />
            </div>
            <div class="event-info">
                <div class="name">
                    {{ event.name }}
                </div>
            </div>
        </div>
    </div>
</template>
<script setup>
import { EventService } from "@/client";
const { event_id } = useRoute().params;
const event = await EventService.getEventEventsEventIdGet(event_id);
</script>
<style scoped lang="scss">
.event-page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    width: 100%;
    align-items: center;

    .event-block {
        display: flex;
        flex-direction: column;
        gap: 20px;
        max-width: 1000px;
        width: 100%;
        .event-image-detail {
            display: flex;
            justify-content: center;
            img {
                width: 100%;
                max-height: 400px;
                object-fit: cover;
                height: auto;
                border-radius: 20px;
            }
        }
        .event-info {
            display: flex;
            flex-direction: column;
            gap: 10px;
            width: 100%;
            .name {
                font-size: 24px;
                font-weight: bold;
                color: #333;
                margin-left: 20px;
            }
        }
    }
}
</style>
