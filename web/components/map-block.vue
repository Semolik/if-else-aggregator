<template>
    <div class="main">
        <div class="map_block" ref="map_block">
            <div :class="['popup', { open: showPopup }]">
                <template v-if="currentPoint">
                    <div class="popup-header">
                        <h3>{{ currentPoint.name }}</h3>
                    </div>
                    <div class="popup-body">
                        <p>
                            <strong>Координаты:</strong>
                            {{ currentPoint.lat.toFixed(5) }},
                            {{ currentPoint.lng.toFixed(5) }}
                        </p>
                        <p>
                            <strong>Цвет маркера:</strong>
                            {{ currentPoint.color }}
                        </p>
                        <p>
                            <strong>Описание:</strong> Lorem ipsum dolor sit
                            amet, consectetur adipiscing elit. Nulla vitae erat
                            at nisi efficitur malesuada.
                        </p>
                    </div>
                    <button class="close-button" @click="closePopup">
                        Закрыть
                    </button>
                </template>
            </div>
            <client-only v-if="width">
                <LMap
                    ref="map"
                    style="width: {{ width }}px;"
                    class="leaflet-wrapper"
                    :zoom="13"
                    :center="[53.347397, 83.778433]"
                    :use-global-leaflet="true"
                    @ready="onMapReady"
                >
                    <LTileLayer
                        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                        attribution='&amp;copy; <a href="https://www.openstreetmap.org/">OpenStreetMap</a> contributors'
                        layer-type="base"
                        name="OpenStreetMap"
                    />
                </LMap>
            </client-only>
        </div>
    </div>
</template>
<script setup>
import { ref } from "vue";
import L, { Draggable } from "leaflet";
import "leaflet/dist/leaflet.css";
import "leaflet.markercluster";
import "leaflet.markercluster/dist/MarkerCluster.css";
import "leaflet.markercluster/dist/MarkerCluster.Default.css";

const map_block = ref(null);
const showPopup = ref(false);

function closePopup() {
    showPopup.value = false;
    setTimeout(() => {
        currentPoint.value = null;
    }, 500); // 0.5 seconds timer
}
const { width } = useElementSize(map_block);
const map = ref(null);
const locations = [
    { name: "Barnaul", lat: 53.347397, lng: 83.778433, color: "red" },
    { name: "Barnaus", lat: 53.2053, lng: 83.4642, color: "green" },
    { name: "Barnaud", lat: 53.2057, lng: 83.4642, color: "red" },
    { name: "Barnauak", lat: 53.2052, lng: 83.4642, color: "red" },
];

function createColoredMarkerIcon(color) {
    return L.divIcon({
        className: "custom-marker",
        html: `
      <svg viewBox="0 0 24 24" style="width: 48px; height: 48px;">
        <path
          d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5S10.62 6.5 12 6.5s2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"
          fill="${color}" />
      </svg>
    `,
        iconSize: [24, 24],
        iconAnchor: [12, 24],
    });
}

const currentPoint = ref(null);
const onMapReady = (mapka) => {
    console.log("Map is ready:", map.value.leafletObject);

    if (map.value?.leafletObject) {
        const markerClusterGroup = L.markerClusterGroup();

        locations.forEach((location) => {
            const marker = L.marker([location.lat, location.lng], {
                icon: createColoredMarkerIcon(location.color),
            });
            marker.on("click", () => {
                showPopup.value = true;
                currentPoint.value = location;
                console.log("click");
            });
            markerClusterGroup.addLayer(marker);
        });

        map.value.leafletObject.addLayer(markerClusterGroup);

        mapka.on("moveend", (event) => {
            const bounds = mapka.getBounds();
            const lowerLeft = bounds.getSouthWest();
            const upperRight = bounds.getNorthEast();
            console.log("lowerLeft:", lowerLeft, "upperRight", upperRight);
        });
    } else {
        console.error("Leaflet map object is not available.");
    }
};
</script>
<style lang="scss" scoped>
.leaflet-wrapper {
    @include md(true) {
        aspect-ratio: 1;
    }
    @include md {
        min-height: 500px;
    }
}
.main {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    .map_block {
        border-radius: 25px;
        overflow: hidden;
        border: 1px solid black;
        position: relative;
        isolation: isolate;
        width: 100%;
        min-height: 200px;
        .leaflet-wrapper {
            z-index: 1;
        }
        .popup {
            position: absolute;
            background: white;

            padding: 20px;
            max-width: 350px;
            right: -350px;
            
            width: 100%;
            transition: right 0.5s ease-in-out;
            top: 0;
            bottom: 0;
            z-index: 2;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            .popup-header h3 {
                margin: 0;
                font-size: 1.5rem;
                color: #333;
            }
            .popup-body p {
                margin: 10px 0;
                font-size: 1rem;
                color: #555;
            }

            .close-button {
                align-self: flex-end;
                padding: 10px 20px;
                background-color: #ff4d4d;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 1rem;
                transition: background-color 0.3s ease;
                &:hover {
                    background-color: #e60000;
                }
            }
            &.open {
                right: 0;
            }
            @include md(true) {
                max-width: 100%;
                right: -100%;
            }
            @include md {
                border-left: 1px solid black;
            }
        }
    }
}
</style>
