<template>
    <LMap
        v-if="coordinates"
        class="leaflet-wrapper-map-point"
        style="height: 300px; width: 100%"
        :zoom="zoom"
        :center="[coordinates.latitude, coordinates.longitude]"
        :use-global-leaflet="true"
    >
        <LTileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&amp;copy; <a href="https://www.openstreetmap.org/">OpenStreetMap</a> contributors'
            layer-type="base"
            name="OpenStreetMap"
        />
        <LMarker
            :lat-lng="[coordinates.latitude, coordinates.longitude]"
            :icon="markerIcon"
        >
            <LPopup>
                <div>{{ popupContent }}</div>
            </LPopup>
        </LMarker>
    </LMap>
</template>

<script setup>
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet";
import L from "leaflet";

const props = defineProps({
    coordinates: {
        type: Object,
        required: true,
        validator: (value) => {
            return (
                value &&
                typeof value.latitude === "number" &&
                typeof value.longitude === "number"
            );
        },
    },
    zoom: {
        type: Number,
        default: 16,
    },
    popupContent: {
        type: String,
        default: "Точка на карте",
    },
});

// Создаем красный маркер
const markerIcon = createColoredMarkerIcon("red");
</script>

<style scoped lang="scss">
.leaflet-wrapper-map-point {
    border-radius: 10px;
    overflow: hidden;
}
</style>
