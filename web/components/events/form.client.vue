<template>
    <app-form full-height max-width="1000px">
        <div class="form-content-container">
            <div class="left">
                <div class="flex gap-2">
                    <div class="flex flex-col gap-1 w-full">
                        <div class="event-form-label">
                            Изображение мероприятия
                        </div>
                        <appInputImage
                            :aspect-ratio="16 / 9"
                            :image-url="imageUrl"
                            @file="(file) => (blobImage = file)"
                            borderRadius="10px"
                        />
                    </div>
                </div>
                <div class="flex gap-2">
                    <div class="flex flex-col gap-1 w-full">
                        <div class="event-form-label">
                            Детальное изображение мероприятия
                        </div>
                        <app-input-files
                            type="file"
                            white
                            min
                            :multiple="false"
                        />
                    </div>
                </div>
                <div class="format-selector">
                    <div class="event-form-label">
                        Выберите формат мероприятия
                    </div>
                    <UTabs
                        color="neutral"
                        :content="false"
                        :items="formats"
                        v-model="selectedFormat"
                    />
                </div>
                <app-input
                    v-model="startDate"
                    label="Дата начала мероприятия"
                    type="datetime-local"
                    white
                />
                <app-input
                    v-model="endDate"
                    label="Дата окончания мероприятия"
                    type="datetime-local"
                    :min="startDate"
                    white
                />
                <app-button active class="mt-auto">
                    Создать мероприятие
                </app-button>
            </div>
            <div class="right">
                <app-input
                    v-model="name"
                    label="Название мероприятия"
                    white
                    :validator="(value) => value.length > 0"
                    @validationState="(state) => (nameIsValid = state)"
                />
                <app-input
                    v-model="description"
                    label="Описание мероприятия"
                    white
                    type="textarea"
                    rows="5"
                />
                <div class="flex gap-2">
                    <div class="flex flex-col gap-1 w-full">
                        <div class="event-form-label">
                            Выберите теги мероприятия
                        </div>
                        <USelectMenu
                            v-model="selectedTags"
                            :items="tags"
                            v-model:search-term="tagsSearchTerm"
                            @update:open="
                                (isOpen) => {
                                    if (!isOpen) {
                                        validateTags();
                                    }
                                }
                            "
                            :class="[
                                'w-full h-[40px]',
                                'event-form-select',
                                { error: !tagsIsValid },
                            ]"
                            :search-input="{
                                placeholder: 'Поиск тегов',
                            }"
                            color="neutral"
                            multiple
                        />
                    </div>

                    <div class="flex flex-col gap-1 w-full">
                        <div class="event-form-label">
                            Выберите категорию мероприятия
                        </div>
                        <USelectMenu
                            v-model="category_id"
                            :items="categories"
                            :class="[
                                'w-full h-[40px]',
                                'event-form-select',
                                { error: !categoriesIsValid },
                            ]"
                            color="neutral"
                            v-model:search-term="categoriesSearchTerm"
                            @update:open="
                                (isOpen) => {
                                    if (!isOpen) {
                                        validateCategories();
                                    }
                                }
                            "
                            :search-input="{
                                placeholder: 'Поиск категории',
                            }"
                        />
                    </div>
                </div>
                <div
                    class="flex flex-col gap-1 w-full"
                    v-if="selectedFormat === 'online'"
                >
                    <div class="event-form-label">
                        Выберите город проведения мероприятия
                    </div>
                    <USelectMenu
                        v-model="city_id"
                        :items="cities"
                        :class="[
                            'w-full h-[40px]',
                            'event-form-select',
                            { error: !cityIsValid },
                        ]"
                        color="neutral"
                        v-model:search-term="citiesSearchTerm"
                        :search-input="{
                            placeholder: 'Поиск города',
                        }"
                        @update:open="
                            (isOpen) => {
                                if (!isOpen) {
                                    validateCity();
                                }
                            }
                        "
                    />
                </div>

                <div
                    class="flex flex-col gap-1 w-full"
                    v-if="selectedFormat === 'offline'"
                >
                    <div class="event-form-label">
                        Адрес проведения мероприятия
                    </div>

                    <USelectMenu
                        v-model="selectedLocation"
                        :class="[
                            'w-full h-[40px]',
                            'event-form-select',
                            { error: !selectedLocationIsValid },
                        ]"
                        color="neutral"
                        :items="searchLocations"
                        v-model:search-term="locationsSearchTerm"
                        :loading="locationsSearchLoading"
                        ignore-filter
                        @update:modelValue="(e) => onSelectUpdate(e)"
                        :search-input="{
                            placeholder: 'Поиск адреса',
                        }"
                    />
                </div>

                <LMap
                    v-if="selectedFormat === 'offline'"
                    ref="map"
                    class="leaflet-wrapper-event-form"
                    style="height: 250px"
                    :zoom="13"
                    :center="[53.347397, 83.778433]"
                    :use-global-leaflet="true"
                    @click="onMapClick"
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
    </app-form>
</template>
<script setup>
import { GeoService, TagsService, CategoriesService } from "~/client";
import L from "leaflet";
const { counterpartyId } = defineProps({
    counterpartyId: {
        type: String,
        required: true,
    },
});
const map = ref(null);
const formats = ref([
    {
        label: "Онлайн",
        value: "online",
    },
    {
        label: "Оффлайн",
        value: "offline",
    },
]);
const selectedFormat = ref(formats.value[0].value);
const name = ref("");
const nameIsValid = ref(false);
const description = ref("");

const now = new Date();
now.setMinutes(0, 0, 0, 0);
const startDate = ref(now.toISOString().slice(0, 16));
const imageUrl = ref("");
const blobImage = ref("");
const end = new Date(now);
end.setHours(end.getHours() + 1);
const endDate = ref(end.toISOString().slice(0, 16));

const tags = ref([]);
const tagsSearchTerm = ref("");
const selectedTags = ref([]);
watch(
    tagsSearchTerm,
    async (value) => {
        tags.value = selectedTags.value
            .filter((tag) => tag.isCreate)
            .concat(
                (await TagsService.getTagsTagsGet(value)).map((tag) => ({
                    label: tag.name,
                    value: tag.id,
                }))
            );

        if (value && tags.value.length === 0) {
            tags.value.push({
                label: `Создать тег "${value}"`,
                value: `create-${value}`,
                isCreate: true,
            });
        }
    },
    {
        immediate: true,
    }
);
const tagsIsValid = ref(true);
const validateTags = () => {
    if (selectedTags.value.length === 0) {
        tagsIsValid.value = false;
    } else {
        tagsIsValid.value = true;
    }
};
watch(selectedTags, validateTags);

const city_id = ref(null);
const cities = ref([]);
const citiesSearchTerm = ref("");
watch(
    citiesSearchTerm,
    async (value) => {
        var filteredCities =
            await GeoService.getAllCitiesGeoCitiesAllGet(value);
        if (filteredCities.length > 0) {
            cities.value = filteredCities.map((city) => ({
                label: city.name,
                value: city.id,
            }));
        } else if (value) {
            cities.value = [
                {
                    label: `Создать город "${value}"`,
                    value: `create-${value}`,
                    isCreate: true,
                },
            ];
        }
    },
    {
        immediate: true,
    }
);
const cityIsValid = ref(true);
const validateCity = () => {
    if (city_id.value === null) {
        cityIsValid.value = false;
    } else {
        cityIsValid.value = true;
    }
};
watch(city_id, validateCity);
const categories = ref([]);
const categoriesSearchTerm = ref("");
const category_id = ref(null);
watch(
    categoriesSearchTerm,
    async (value) => {
        categories.value = (
            await CategoriesService.getCategoriesCategoriesGet(null, value)
        ).map((category) => ({
            label: category.name,
            value: category.id,
        }));
    },
    {
        immediate: true,
    }
);
const categoriesIsValid = ref(true);
const validateCategories = () => {
    if (category_id.value === null) {
        categoriesIsValid.value = false;
    } else {
        categoriesIsValid.value = true;
    }
};
watch(category_id, validateCategories);
const selectedLocation = ref(null);
const locationsSearchLoading = ref(false);
const locationsSearchTerm = ref("");
const searchLocations = ref([]);
const locationsSearchTermDebounced = debouncedRef(locationsSearchTerm, 300);
let request_id = ref(0);
watch(
    locationsSearchTermDebounced,
    async (value) => {
        if (value) {
            request_id.value++;
            const currentRequestId = request_id.value;
            locationsSearchLoading.value = true;
            const results =
                await GeoService.geocoderRequestGeoGeocodeGet(value);
            if (currentRequestId !== request_id.value) {
                return;
            }

            locationsSearchLoading.value = false;
            searchLocations.value = results.map((item) => ({
                label: item.name,
                value: item.coordinates,
            }));
        } else {
            locationsSearchLoading.value = false;
            searchLocations.value = [];
        }
    },
    {
        immediate: true,
    }
);
const selectedLocationIsValid = ref(true);
const validateLocation = () => {
    if (selectedLocation.value === null) {
        selectedLocationIsValid.value = false;
    } else {
        selectedLocationIsValid.value = true;
    }
};
watch(selectedLocation, validateLocation);
const clearMarkers = () => {
    map.value.leafletObject.eachLayer((layer) => {
        if (layer instanceof L.Marker) {
            map.value.leafletObject.removeLayer(layer);
        }
    });
};
const updateSelectedLocation = async (lat, lng) => {
    if (!map.value) return;
    clearMarkers();
    L.marker([lat, lng], {
        icon: createColoredMarkerIcon("red"),
    }).addTo(map.value.leafletObject);
    const address =
        await GeoService.coordinatesToAddressGeoGeocodeCoordinatesToAddressGet(
            lat,
            lng
        );
    selectedLocation.value = {
        label: address.name,
        value: {
            latitude: lat,
            longitude: lng,
        },
    };
};
function onMapClick(e) {
    const { lat, lng } = e.latlng;
    if (!map.value) return;
    updateSelectedLocation(lat, lng);
}
const onSelectUpdate = (value) => {
    const { latitude, longitude } = value.value;
    updateSelectedLocation(latitude, longitude);
    map.value.leafletObject.setView([latitude, longitude], 13);
};
</script>
<style>
.format-selector .bg-\(--ui-bg-elevated\) {
    background-color: white;
}
.event-form-select.error {
    --ui-border-accented: red;
}
</style>
<style scoped lang="scss">
.form-content-container {
    display: grid;
    grid-template-columns: 300px 1fr;
    gap: 20px;
    width: 100%;
    --ui-border-accented: transparent;

    .event-form-label {
        font-size: 14px;
        color: $text-color;
        text-decoration: none;
        margin-left: 3px;
    }

    .format-selector {
        display: flex;
        flex-direction: column;
        gap: 5px;
    }
    .left {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
    }
    .right {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
    }
    .leaflet-wrapper-event-form {
        grid-column: 1 / -1;
        border-radius: 10px;
    }
}
</style>
