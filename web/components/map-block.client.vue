<template>
    <div class="main">
        <div
            :class="[
                'map_block',
                { 'not-selected': !selectedCity },
                { listView },
            ]"
            ref="map_block"
        >
            <div class="not-selected-overlay" v-if="!selectedCity">
                <div class="not-selected-text">
                    Выберите город, чтобы увидеть мероприятия
                </div>
            </div>
            <div class="list-view-label">
                <span>Мероприятия в городе </span>{{ selectedCity?.name }}
            </div>

            <div class="view-toggles-container" v-if="selectedCity">
                <div
                    class="view-toggle area-toggle"
                    @click.prevent="showInArea = !showInArea"
                >
                    <USwitch
                        color="neutral"
                        label="Из выбранной на карте области"
                        class="switch"
                        :model-value="showInArea"
                    />
                </div>
                <div class="view-toggle" @click.prevent="listView = !listView">
                    <USwitch
                        color="neutral"
                        label="Показать списком"
                        class="switch"
                        :model-value="listView"
                    />
                </div>
            </div>

            <LMap
                v-if="width && !listView && mounted"
                ref="map"
                class="leaflet-wrapper"
                :zoom="13"
                :center="
                    selectedCity
                        ? [
                              selectedCity.coordinates.latitude,
                              selectedCity.coordinates.longitude,
                          ]
                        : [55.7558, 37.6173]
                "
                :use-global-leaflet="true"
                @ready="onMapReady"
                :key="selectedCity ? selectedCity.id : 'default'"
                @moveend="onMove"
            >
                <LTileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&amp;copy; <a href="https://www.openstreetmap.org/">OpenStreetMap</a> contributors'
                    layer-type="base"
                    name="OpenStreetMap"
                />
            </LMap>
            <div class="list-view" v-if="listView" id="list-view">
                <div class="list-view-content">
                    <nuxt-link
                        :to="{
                            name: routesNames.eventsEventId,
                            params: {
                                event_id: event.id,
                            },
                        }"
                        v-for="event in events"
                        :key="event.id"
                        class="event-item"
                    >
                        <div v-if="event.use_marking" class="is-marking"></div>
                        <div class="event-name">
                            {{ event.name }}
                        </div>
                        <div class="tags">
                            <div
                                :class="[
                                    'tag format',
                                    { online: event.online },
                                ]"
                            >
                                {{ event.online ? "Онлайн" : "Оффлайн" }}
                            </div>
                            <div
                                :to="{
                                    name: routesNames.tagsTagId,
                                    params: {
                                        tag_id: tag.id,
                                    },
                                }"
                                :class="[
                                    'tag',
                                    {
                                        is_favorite: tag.is_favorite,
                                    },
                                ]"
                                v-for="tag in event.tags"
                                :key="tag.id"
                            >
                                {{ tag.name }}
                            </div>
                            <div class="tag">
                                {{ getDateString(event) }}
                            </div>
                            <div class="tag">
                                {{ event.location }}
                            </div>
                        </div>
                        <UAvatarGroup :max="2" class="mt-2" size="sm">
                            <UAvatar
                                :src="expert.image"
                                :alt="expert.name"
                                v-for="expert in event.experts"
                            />
                        </UAvatarGroup>
                    </nuxt-link>
                </div>
            </div>
        </div>
        <UModal
            v-model:open="showPopup"
            title="Информация о мероприятии"
            :ui="{
                content:
                    'top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[calc(100vw-2rem)] max-w-lg max-h-[calc(90dvh-2rem)] sm:max-h-[calc(90dvh-4rem)] rounded-lg shadow-lg ring ring-(--ui-border) max-w-[400px]',
            }"
        >
            <template #body>
                <div class="event-info">
                    <template v-if="currentEvent">
                        <img
                            :src="currentEvent.preview_image"
                            :alt="currentEvent.name"
                            class="image"
                        />

                        <div class="popup-header">
                            <div class="name">
                                {{ currentEvent.name }}
                                <div
                                    v-if="currentEvent.use_marking"
                                    class="is-marking"
                                ></div>
                            </div>
                            <div class="tags">
                                <div
                                    :class="[
                                        'tag format',
                                        { online: currentEvent.online },
                                    ]"
                                >
                                    {{
                                        currentEvent.online
                                            ? "Онлайн"
                                            : "Оффлайн"
                                    }}
                                </div>
                                <div class="tag">
                                    {{ getDateString(currentEvent) }}
                                </div>
                                <nuxt-link
                                    :class="[
                                        'tag',
                                        {
                                            is_favorite: tag.is_favorite,
                                        },
                                    ]"
                                    v-for="tag in currentEvent.tags"
                                    :key="tag.id"
                                    @click="closePopup"
                                    :to="{
                                        name: routesNames.tagsTagId,
                                        params: {
                                            tag_id: tag.id,
                                        },
                                    }"
                                >
                                    {{ tag.name }}
                                </nuxt-link>
                            </div>
                        </div>
                        <div class="popup-body">
                            <p>
                                <strong>Локация:</strong>
                                {{ currentEvent.location }}
                            </p>
                        </div>
                        <p class="flex-col flex gap-2">
                            <strong>Эксперты</strong>
                            <UAvatarGroup :max="2" size="xl">
                                <UAvatar
                                    :src="expert.image"
                                    :alt="expert.name"
                                    v-for="expert in currentEvent.experts"
                                />
                            </UAvatarGroup>
                        </p>
                        <app-button
                            class="event-button"
                            active
                            :to="{
                                name: routesNames.eventsEventId,
                                params: {
                                    event_id: currentEvent.id,
                                },
                            }"
                            @click="closePopup"
                        >
                            Открыть
                        </app-button>
                    </template>
                </div>
            </template>
        </UModal>
    </div>
</template>

<script setup>
import { routesNames } from "@typed-router";
import { useAppStateStore } from "~/stores/app-state";
import { EventService, GeoService } from "~/client";
import { useAuthStore } from "~/stores/auth";
import { ref } from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "leaflet.markercluster";
import "leaflet.markercluster/dist/MarkerCluster.css";
import "leaflet.markercluster/dist/MarkerCluster.Default.css";

const authStore = useAuthStore();

const appStateStore = useAppStateStore();
const { city_id, selectedCity } = storeToRefs(appStateStore);
const showInArea = ref(false);
const map_block = ref(null);
const showPopup = ref(false);
const currentEvent = ref(null);
const { width } = useElementSize(map_block);
const map = ref(null);
const listView = ref(false);
const events = ref([]);
const mounted = ref(false);

onMounted(() => {
    mounted.value = true;
});
const mapHeight = ref(0);
const mapHeightString = computed(() => `${mapHeight.value}px`);
const getPointsClusterGroup = (events) => {
    const markerClusterGroup = L.markerClusterGroup({
        showCoverageOnHover: false,
    });
    for (const event of events) {
        const marker = L.marker(
            event.coordinates
                ? [event.coordinates.latitude, event.coordinates.longitude]
                : [
                      event.city.coordinates.latitude,
                      event.city.coordinates.longitude,
                  ],

            {
                icon: event.use_marking
                    ? createAnimatedMarkerIcon()
                    : event.tags.some((tag) => tag.is_favorite)
                      ? createColoredMarkerIcon("blue")
                      : createColoredMarkerIcon("red"),
            }
        );

        marker.on("click", () => {
            showPopup.value = true;
            currentEvent.value = event;
        });

        markerClusterGroup.addLayer(marker);
    }
    return markerClusterGroup;
};
const showPoints = (events) => {
    if (!map.value?.leafletObject) {
        return;
    }
    map.value.leafletObject.addLayer(getPointsClusterGroup(events));
};
const initCoordinates = reactive({
    leftBottom: { latitude: 0, longitude: 0 },
    rightTop: { latitude: 0, longitude: 0 },
});
const currentCoordinates = reactive({
    leftBottom: { latitude: 0, longitude: 0 },
    rightTop: { latitude: 0, longitude: 0 },
});
const showEventsInArea = async (
    leftBottomLat,
    leftBottomLng,
    rightTopLat,
    rightTopLng
) => {
    events.value = await EventService.getEventsInAreaEventsGet(
        leftBottomLat,
        leftBottomLng,
        rightTopLat,
        rightTopLng
    );
    if (map.value?.leafletObject) {
        map.value.leafletObject.eachLayer((layer) => {
            if (
                layer instanceof L.Marker ||
                layer instanceof L.MarkerClusterGroup
            ) {
                map.value.leafletObject.removeLayer(layer);
            }
        });
        map.value.leafletObject.addLayer(getPointsClusterGroup(events.value));
    }
};

const onMove = async (event) => {
    const { lat: leftBottomLat, lng: leftBottomLng } = event.target
        .getBounds()
        .getSouthWest();
    const { lat: rightTopLat, lng: rightTopLng } = event.target
        .getBounds()
        .getNorthEast();
    currentCoordinates.leftBottom.latitude = leftBottomLat;
    currentCoordinates.leftBottom.longitude = leftBottomLng;
    currentCoordinates.rightTop.latitude = rightTopLat;
    currentCoordinates.rightTop.longitude = rightTopLng;

    if (
        leftBottomLat < initCoordinates.leftBottom.latitude ||
        leftBottomLng < initCoordinates.leftBottom.longitude ||
        rightTopLat > initCoordinates.rightTop.latitude ||
        rightTopLng > initCoordinates.rightTop.longitude
    ) {
        await showEventsInArea(
            leftBottomLat,
            leftBottomLng,
            rightTopLat,
            rightTopLng
        );
    }
};
watch([listView, showInArea], async ([newValue, showInArea]) => {
    if (newValue) {
        if (showInArea) {
            await showEventsInArea(
                currentCoordinates.leftBottom.latitude,
                currentCoordinates.leftBottom.longitude,
                currentCoordinates.rightTop.latitude,
                currentCoordinates.rightTop.longitude
            );
        } else {
            events.value =
                await GeoService.getEventsByCityGeoCitiesCityIdEventsGet(
                    city_id.value
                );
        }
    } else {
        showEventsInArea(
            currentCoordinates.leftBottom.latitude,
            currentCoordinates.leftBottom.longitude,
            currentCoordinates.rightTop.latitude,
            currentCoordinates.rightTop.longitude
        );
    }
});
const onMapReady = async (mapka) => {
    const { lat: leftBottomLat, lng: leftBottomLng } = mapka
        .getBounds()
        .getSouthWest();
    const { lat: rightTopLat, lng: rightTopLng } = mapka
        .getBounds()
        .getNorthEast();
    initCoordinates.leftBottom.latitude = leftBottomLat;
    initCoordinates.leftBottom.longitude = leftBottomLng;
    initCoordinates.rightTop.latitude = rightTopLat;
    initCoordinates.rightTop.longitude = rightTopLng;
    currentCoordinates.leftBottom.latitude = leftBottomLat;
    currentCoordinates.leftBottom.longitude = leftBottomLng;
    currentCoordinates.rightTop.latitude = rightTopLat;
    currentCoordinates.rightTop.longitude = rightTopLng;

    mapHeight.value = mapka._size.y;
    if (map.value?.leafletObject) {
        events.value = await GeoService.getEventsByCityGeoCitiesCityIdEventsGet(
            city_id.value
        );
        showPoints(events.value);
    } else {
        console.error("Leaflet map object is not available.");
    }
};
watch([city_id, () => authStore.logined], async (newCityId) => {
    if (newCityId) {
        listView.value = false;
        events.value = await GeoService.getEventsByCityGeoCitiesCityIdEventsGet(
            city_id.value
        );
        map.value.leafletObject.eachLayer((layer) => {
            if (layer instanceof L.Marker) {
                map.value.leafletObject.removeLayer(layer);
            }
        });
        showPoints(events.value);
    }
});
function closePopup() {
    showPopup.value = false;
    setTimeout(() => {
        currentEvent.value = null;
    }, 500); // 0.5 seconds timer
}
</script>
<style lang="scss">
@include md(true) {
    .listView .view-toggles-container {
        .switch {
            width: 100%;

            .ms-2.text-sm {
                width: 100%;
                text-align: center;
            }
        }
    }
}
</style>
<style lang="scss" scoped>
.is-marking {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background-color: black;
    animation: pulse 1s infinite ease-in-out;
    position: absolute;
    top: 10px;
    right: 5px;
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

        @include md(true) {
            display: flex;
            flex-direction: column;
        }

        .leaflet-wrapper {
            @include md(true) {
                aspect-ratio: 1;
            }

            @include md {
                min-height: 500px;
            }
        }

        &.listView {
            height: v-bind(mapHeightString);

            @include sm(true) {
                height: 70vh;

                .leaflet-wrapper {
                    aspect-ratio: none;
                }
            }

            .list-view-label {
                display: block;
            }

            .list-view {
                max-height: 100%;

                bottom: 10px;
                background-color: white;
                z-index: 2;
                overflow: hidden;
                border-radius: 15px;

                @include md {
                    position: absolute;
                    top: 50px;
                    left: 0;
                    right: 0;
                }

                @include md(true) {
                    max-height: calc(100% - 10px);
                    overflow-y: auto;
                }

                ::-webkit-scrollbar {
                    width: 6px;
                }

                .list-view-content {
                    display: grid;
                    grid-template-columns: repeat(
                        auto-fill,
                        minmax(250px, 1fr)
                    );
                    gap: 10px;

                    @include md {
                        max-height: calc(100% - 10px);
                        overflow-y: auto;
                    }

                    margin: 5px;
                    padding: 10px;

                    @include md(true) {
                        padding: 5px;
                        margin-top: 0;
                    }

                    .event-item {
                        display: flex;
                        position: relative;
                        flex-direction: column;
                        gap: 5px;
                        padding: 10px;
                        border-radius: 10px;
                        border: 1px solid $text-color;
                        cursor: pointer;

                        .tag {
                            padding: 0px 10px;
                            border: 1px solid transparent;

                            &.format {
                                cursor: pointer;
                            }
                        }

                        &:hover {
                            background-color: $text-color;
                            color: white;

                            .tag {
                                background-color: black;
                                border-color: white;
                                color: white;
                            }

                            .is-marking {
                                background-color: #00ffcc;
                            }
                        }
                    }

                    @keyframes pulse {
                        0% {
                            transform: scale(1);
                            opacity: 0.4;
                        }

                        50% {
                            transform: scale(1.3);
                            opacity: 1;
                        }

                        100% {
                            transform: scale(1);
                            opacity: 0.4;
                        }
                    }
                }
            }
        }

        &:not(.listView) .view-toggles-container .area-toggle {
            display: none;
        }

        &.listView .view-toggles-container {
            @include md(true) {
                position: static;
                padding: 10px;
                flex-wrap: wrap;

                .view-toggle {
                    flex-grow: 1;
                }

                .switch {
                    width: 100%;

                    label {
                        width: 100%;
                    }
                }
            }

            @include sm(true) {
                flex-direction: column-reverse;
            }
        }

        .view-toggles-container {
            position: absolute;
            top: 10px;
            right: 10px;
            z-index: 2;
            display: flex;
            gap: 5px;

            .view-toggle {
                display: flex;
                border: 1px solid $text-color;
                background-color: white;
                border-radius: 15px;
                padding: 5px;
                padding-right: 10px;
            }
        }

        .list-view-label {
            display: none;

            z-index: 2;
            padding: 10px;
            text-align: center;
            font-size: 16px;

            @include md {
                position: absolute;
                top: 10px;
                text-align: left;
                left: 10px;
                padding: 5px;
            }
        }

        .leaflet-wrapper {
            z-index: 1;
        }

        &.not-selected {
            .leaflet-wrapper {
                filter: blur(8px);
            }

            .not-selected-overlay {
                position: absolute;
                inset: 0;
                background-color: rgba(0, 0, 0, 0.5);
                display: flex;
                justify-content: center;
                align-items: center;
                z-index: 2;

                .not-selected-text {
                    color: white;

                    text-align: center;
                    padding: 10px;
                }
            }
        }
    }
}

.tags {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;

    .tag {
        background-color: $tertiary-bg;
        padding: 3px 10px;
        border-radius: 10px;
        font-size: 14px;
        color: #555;
        text-decoration: none;
        cursor: pointer;

        &.is_favorite {
            background-color: $accent-red-light;
            color: $text-color;
        }

        &:hover {
            background-color: $text-color;
            color: white;
        }

        &.format {
            cursor: default;
            background-color: hsl(101, 100%, 60%);
            color: $text-color;

            &.online {
                background-color: hsl(0, 100%, 60%);
                color: #fff;
            }
        }
    }
}

.event-info {
    display: flex;
    flex-direction: column;
    gap: 10px;

    .image {
        aspect-ratio: 16/9;
        width: 100%;
        border-radius: 10px;
        object-fit: cover;
    }

    .popup-header {
        display: flex;
        flex-direction: column;
        gap: 5px;

        .name {
            font-size: 20px;
            font-weight: bold;
            position: relative;
            &:has(.is-marking) {
                padding-right: 20px;
            }
        }
    }

    .popup-body {
        p {
            margin-bottom: 10px;
        }
    }
}
</style>
