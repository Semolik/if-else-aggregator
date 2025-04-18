<script setup>
import { useAppStateStore } from "~/stores/app-state";
import { GeoService } from "~/client";
import { ref } from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "leaflet.markercluster";
import "leaflet.markercluster/dist/MarkerCluster.css";
import "leaflet.markercluster/dist/MarkerCluster.Default.css";

const appStateStore = useAppStateStore();
const { city_id, selectedCity } = storeToRefs(appStateStore);

const map_block = ref(null);
const showPopup = ref(false);
const currentEvent = ref(null);
const { width } = useElementSize(map_block);
const map = ref(null);

const events = ref([]);
watch(city_id, async (newCityId) => {
    if (newCityId) {
        events.value = await GeoService.getEventsByCityGeoCitiesCityIdEventsGet(
            city_id.value
        );
    }
});

const onMapReady = async (mapka) => {
    if (map.value?.leafletObject) {
        const markerClusterGroup = L.markerClusterGroup();
        events.value = await GeoService.getEventsByCityGeoCitiesCityIdEventsGet(
            city_id.value
        );
        for (const event of events.value) {
            const marker = L.marker(
                [event.coordinates.latitude, event.coordinates.longitude],
                {
                    icon: createColoredMarkerIcon("blue"), // Цвет маркера
                }
            );

            marker.on("click", () => {
                showPopup.value = true;
                currentEvent.value = event;
            });

            markerClusterGroup.addLayer(marker);
        }

        map.value.leafletObject.addLayer(markerClusterGroup);
    } else {
        console.error("Leaflet map object is not available.");
    }
};

function closePopup() {
    showPopup.value = false;
    setTimeout(() => {
        currentEvent.value = null;
    }, 500); // 0.5 seconds timer
}
</script>

<template>
    <div class="main">
        <div class="map_block" ref="map_block">
            <div :class="['popup', { open: showPopup }]">
                <template v-if="currentEvent">
                    <div class="popup-header">
                        <h3>{{ currentEvent.name }}</h3>
                    </div>
                    <div class="popup-body">
                        <p>
                            <strong>Описание:</strong>
                            {{ currentEvent.description }}
                        </p>
                        <p>
                            <strong>Дата начала:</strong>
                            {{
                                new Date(
                                    currentEvent.start_date
                                ).toLocaleString()
                            }}
                        </p>
                        <p>
                            <strong>Дата окончания:</strong>
                            {{
                                new Date(currentEvent.end_date).toLocaleString()
                            }}
                        </p>
                        <p>
                            <strong>Локация:</strong>
                            {{ currentEvent.location }}
                        </p>
                    </div>
                    <button class="close-button" @click="closePopup">
                        Закрыть
                    </button>
                </template>
            </div>

            <LMap
                v-if="width && selectedCity"
                ref="map"
                class="leaflet-wrapper"
                :zoom="13"
                :center="[
                    selectedCity.coordinates.latitude,
                    selectedCity.coordinates.longitude,
                ]"
                :use-global-leaflet="true"
                @ready="onMapReady"
                :key="selectedCity.id"
            >
                <LTileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&amp;copy; <a href="https://www.openstreetmap.org/">OpenStreetMap</a> contributors'
                    layer-type="base"
                    name="OpenStreetMap"
                />
            </LMap>
        </div>
    </div>
</template>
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
