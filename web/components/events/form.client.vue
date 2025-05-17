<template>
    <app-form max-width="1000px">
        <template #top>
            <UBreadcrumb :items="sections" />
        </template>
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
                    <div
                        class="flex flex-col gap-1 w-full"
                        v-if="!eventId || (event && !event.detail_image)"
                    >
                        <div class="event-form-label">
                            Детальное изображение мероприятия
                        </div>
                        <app-input-files
                            type="file"
                            white
                            min
                            :multiple="false"
                            v-model="files"
                            accept="image/*"
                        />
                    </div>
                    <app-button
                        v-else
                        class="w-full"
                        red
                        active
                        @click="
                            () => {
                                deleteDetailImage = true;
                                event.detail_image = null;
                            }
                        "
                    >
                        Удалить детальное изображение
                    </app-button>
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
                    :type="periodic ? 'date' : 'datetime-local'"
                    white
                />

                <app-input
                    v-model="endDate"
                    label="Дата окончания мероприятия"
                    :type="periodic ? 'date' : 'datetime-local'"
                    :min="minDate"
                    white
                /><UCheckbox
                    v-model="registrationClosed"
                    color="neutral"
                    :style="{ '--ui-border-accented': 'black' }"
                    label="Закрыть регистрацию на мероприятие"
                    v-if="session"
                />

                <app-input
                    label="Сортировка"
                    white
                    v-model="order"
                    type="number"
                    v-if="authStore.isModeratorOrAdmin"
                />

                <teleport
                    :to="teleportButton"
                    v-if="teleportButton"
                    :disabled="$viewport.isGreaterThan('md')"
                >
                    <app-button
                        class="mt-auto"
                        v-if="event?.periodic"
                        :active="event?.periodic"
                        :to="{
                            name: routesNames.lk.eventId.eventIdSessions,
                            params: { event_id: eventId },
                        }"
                    >
                        Периодичность
                    </app-button>
                    <app-button
                        :active="buttonActive"
                        @click="save"
                        :class="{ 'mt-auto': !event?.periodic }"
                    >
                        {{ eventId ? "Сохранить" : "Создать" }} мероприятие
                    </app-button>
                    <app-button
                        v-if="eventId"
                        red
                        active
                        light
                        @click="deleteEventModalOpen = true"
                    >
                        Удалить мероприятие
                    </app-button>
                </teleport>
            </div>
            <div class="right">
                <app-input
                    v-model="name"
                    label="Название мероприятия"
                    white
                    :validator="(value) => value.length > 0"
                    @validationState="(state) => (nameIsValid = state)"
                />
                <div class="flex gap-1 flex-col">
                    <UCheckbox
                        v-model="periodic"
                        color="neutral"
                        :style="{ '--ui-border-accented': 'black' }"
                        label="Повторяющееся мероприятие"
                    />
                    <UCheckbox
                        v-model="use_marking"
                        color="neutral"
                        :style="{ '--ui-border-accented': 'black' }"
                        label="Помечать на карте"
                        description="Если мероприятие хотят посетить известные люди"
                    />
                </div>
                <app-input
                    v-model="link"
                    label="Ссылка на внешний ресурс"
                    white
                    :validator="linkValidator"
                    @validationState="(state) => (LinkIsValid = state)"
                />
                <app-input
                    v-model="description"
                    label="Описание мероприятия"
                    white
                    type="textarea"
                    rows="5"
                />
                <div class="flex gap-2 flex-col md:flex-row">
                    <div class="flex flex-col gap-1 w-full">
                        <div class="event-form-label">Выберите теги</div>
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
                                'flex-grow h-[40px] max-w-[83vw] md:max-w-[315px]',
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
                        <div class="event-form-label">Выберите категорию</div>
                        <USelectMenu
                            v-model="category_id"
                            :items="categories"
                            :class="[
                                'flex-grow h-[40px] max-w-[83vw] md:max-w-[315px]',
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
                    class="flex flex-col gap-1"
                    v-if="selectedFormat === 'online'"
                >
                    <div class="event-form-label">
                        Выберите город проведения мероприятия
                    </div>
                    <USelectMenu
                        v-model="selectedCity"
                        :items="cities"
                        :class="[
                            'w-full h-[40px] max-w-[83vw]',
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
                    class="flex flex-col gap-1"
                    v-if="selectedFormat === 'offline'"
                >
                    <div class="event-form-label">
                        Адрес проведения мероприятия
                    </div>

                    <USelectMenu
                        v-model="selectedLocation"
                        :class="[
                            'h-[40px] w-full md:max-w-[33vw] max-w-[315px]',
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
                    @ready="onMapReady"
                    :center="
                        mostPopularCity
                            ? [
                                  mostPopularCity.coordinates.latitude,
                                  mostPopularCity.coordinates.longitude,
                              ]
                            : [55.751244, 37.618423]
                    "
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
            <div ref="teleportButton" id="teleport-button"></div>
            <UModal
                v-model:open="deleteEventModalOpen"
                title="Удалить мероприятие"
                ><template #body>
                    <div class="flex flex-col gap-4">
                        <div>
                            Вы уверены, что хотите удалить мероприятие? Это
                            действие необратимо.
                        </div>
                        <div class="grid gap-4 grid-cols-2">
                            <app-button red active @click="deleteEvent">
                                Да
                            </app-button>
                            <app-button
                                active
                                @click="deleteEventModalOpen = false"
                            >
                                Нет
                            </app-button>
                        </div>
                    </div>
                </template>
            </UModal>
            <UModal
                v-model:open="approveChangesModalOpen"
                title="Подтвердите изменения"
                ><template #body>
                    <div class="flex flex-col gap-4">
                        <div>{{ approveChangesModalText }}</div>
                        <div class="grid gap-4 grid-cols-2">
                            <app-button
                                red
                                active
                                @click="
                                    approveChanges = true;
                                    approveChangesModalOpen = false;
                                    save();
                                "
                            >
                                Да
                            </app-button>
                            <app-button
                                active
                                @click="approveChangesModalOpen = false"
                            >
                                Нет
                            </app-button>
                        </div>
                    </div>
                </template>
            </UModal>
            <UModal
                v-model:open="approveChangesModalOpen"
                title="Подтвердите изменения"
                ><template #body>
                    <div class="flex flex-col gap-4">
                        <div>{{ approveChangesModalText }}</div>
                        <div class="grid gap-4 grid-cols-2">
                            <app-button
                                red
                                active
                                @click="
                                    approveChanges = true;
                                    approveChangesModalOpen = false;
                                    save();
                                "
                            >
                                Да
                            </app-button>
                            <app-button
                                active
                                @click="approveChangesModalOpen = false"
                            >
                                Нет
                            </app-button>
                        </div>
                    </div>
                </template>
            </UModal>
            <UModal
                v-model:open="rejectPendingRegistrationsModalOpened"
                title="Отклонить не рассмотренные заявки?"
            >
                <template #body>
                    <div class="grid gap-4 grid-cols-2">
                        <app-button
                            red
                            active
                            @click="
                                () => {
                                    rejectPendingRegistrations = true;
                                    rejectPendingRegistrationsModalOpened = false;
                                    save();
                                }
                            "
                        >
                            Да
                        </app-button>
                        <app-button
                            active
                            @click="
                                () => {
                                    rejectPendingRegistrations = false;
                                    rejectPendingRegistrationsModalOpened = false;
                                    save();
                                }
                            "
                        >
                            Нет
                        </app-button>
                    </div>
                </template>
            </UModal>
        </div>
    </app-form>
</template>
<script setup>
import {
    GeoService,
    TagsService,
    CategoriesService,
    CounterpartiesService,
    EventService,
    EventsSessionsService,
} from "~/client";
import { useAuthStore } from "@/stores/auth";

import { routesNames } from "@typed-router";
import L from "leaflet";
const authStore = useAuthStore();
const props = defineProps({
    counterpartyId: {
        type: String,
        required: false,
        default: null,
    },
    eventId: {
        type: String,
        required: false,
        default: null,
    },
});

const sections = props.eventId
    ? [
          ...(inject("sections") || []),
          {
              label: props.eventId
                  ? "Редактировать мероприятие"
                  : "Создать мероприятие",
              to: props.eventId
                  ? {
                        name: routesNames.lk.eventId.index,
                        params: { event_id: props.eventId },
                    }
                  : {
                        name: routesNames.lk.eventsNew,
                    },
          },
      ]
    : null;
const isoDateToString = (str) => {
    const date = new Date(str);
    date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
    return date.toISOString().slice(0, 16);
};
const rejectPendingRegistrations = ref(null);
const rejectPendingRegistrationsModalOpened = ref(false);
const teleportButton = ref(null);
const event = ref(null);
const deleteEventModalOpen = ref(false);
const map = ref(null);
const files = ref([]);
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
const link = ref("");
const nameIsValid = ref(false);
const description = ref("");
const order = ref(0);
const now = new Date();
const periodic = ref(false);
const session = ref(null);
const use_marking = ref(false);
if (now.getMinutes() !== 0) {
    now.setHours(now.getHours() + 1, 0, 0, 0);
}
const localTime = isoDateToString(now.getTime());
const startDate = ref(localTime);
const imageUrl = ref("");
const blobImage = ref(null);

const start = new Date();
const endDate = ref(isoDateToString(start.getTime() + 3600000));
const minDate = ref(endDate.value);
watch(startDate, (value) => {
    if (new Date(value) >= new Date(endDate.value)) {
        const newEnd = new Date(new Date(value).getTime() + 3600000);
        endDate.value = isoDateToString(newEnd.getTime());
        console.log(new Date(value) >= new Date(endDate.value));
    }
    if (periodic.value) {
        const newEnd = new Date(new Date(value).getTime() + 86400000);
        minDate.value = isoDateToString(newEnd.getTime()).slice(0, 10);
        if (minDate.value > endDate.value) {
            endDate.value = minDate.value;
        }
    } else {
        minDate.value = isoDateToString(
            new Date(value).getTime() -
                new Date(value).getTimezoneOffset() * 60000
        );
    }
});
const tags = ref([]);
const tagsSearchTerm = ref("");
const selectedTags = ref([]);
watch(
    tagsSearchTerm,
    async (value) => {
        const existingTags = (await TagsService.getTagsTagsGet(value)).map(
            (tag) => ({
                label: tag.name,
                value: tag.name,
            })
        );

        const createdTags = selectedTags.value.filter(
            (tag) =>
                tag.isCreate && !existingTags.some((t) => t.value === tag.value)
        );

        tags.value = createdTags.concat(existingTags);

        if (
            value &&
            !existingTags.some((tag) => tag.label === value) &&
            !tags.value.some((tag) => tag.value === `create-${value}`)
        ) {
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

const selectedCity = ref(null);
const mostPopularCity = ref(null);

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
    if (selectedCity.value === null) {
        cityIsValid.value = false;
    } else {
        cityIsValid.value = true;
    }
};
watch(selectedCity, validateCity);
const categories = ref([]);
const categoriesSearchTerm = ref("");
const category_id = ref(null);
const registrationClosed = ref(false);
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
const request_id = ref(0);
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

const clearMarkers = () => {
    if (!map.value) return;
    map.value.leafletObject.eachLayer((layer) => {
        if (layer instanceof L.Marker) {
            map.value?.leafletObject.removeLayer(layer);
        }
    });
};
const LinkIsValid = ref(link.value.length === 0);
const linkValidator = () => {
    if (!link.value) return true;
    const expression =
        /https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)/;
    const regex = new RegExp(expression);
    return link.value.match(regex);
};
const addLocationToMap = (lat, lng) => {
    if (!map.value) return;
    L.marker([lat, lng], {
        icon: createColoredMarkerIcon("red"),
    }).addTo(map.value.leafletObject);
};
const updateSelectedLocation = async (lat, lng) => {
    if (!map.value) return;
    clearMarkers();
    addLocationToMap(lat, lng);
    locationsSearchLoading.value = true;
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
    locationsSearchLoading.value = false;
};
function onMapClick(e) {
    const { lat, lng } = e.latlng;
    if (!map.value) return;
    updateSelectedLocation(lat, lng);
}
watch(selectedLocation, (val) => {
    validateLocation();
    if (val) {
        clearMarkers();
        addLocationToMap(val.value.latitude, val.value.longitude);
    }
});
const onSelectUpdate = (value) => {
    const { latitude, longitude } = value.value;
    updateSelectedLocation(latitude, longitude);
    map.value.leafletObject.setView([latitude, longitude], 13);
};
const formIsValid = computed(() => {
    return !!(
        nameIsValid.value &&
        selectedTags.value.length > 0 &&
        category_id.value &&
        startDate.value &&
        endDate.value &&
        LinkIsValid.value &&
        (selectedFormat.value === "online"
            ? selectedCity.value
            : selectedLocation.value) &&
        (event.value ? true : blobImage.value)
    );
});
function areSetsEqual(set1, set2) {
    if (set1.size !== set2.size) return false;

    for (let item of set1) {
        if (!set2.has(item)) return false;
    }

    return true;
}
const deleteDetailImage = ref(false);
const approveChanges = ref(false);
const approveChangesModalOpen = ref(false);
const approveChangesModalText = ref("");
const formIsChanged = computed(() => {
    if (!event.value) {
        return true;
    }
    const set1 = new Set(selectedTags.value.map((tag) => tag.value));
    const set2 = new Set(event.value.tags.map((tag) => tag.name));

    return !!(
        name.value !== event.value.name ||
        link.value !== event.value.link ||
        description.value !== event.value.description ||
        startDate.value !== event.value.start_date ||
        endDate.value !== event.value.end_date ||
        periodic.value !== event.value.periodic ||
        order.value !== event.value.order ||
        selectedFormat.value !== (event.value.online ? "online" : "offline") ||
        selectedCity.value?.value !== event.value.city?.id ||
        selectedLocation.value?.value.latitude !==
            event.value.coordinates?.latitude ||
        selectedLocation.value?.value.longitude !==
            event.value.coordinates?.longitude ||
        !areSetsEqual(set1, set2) ||
        blobImage.value ||
        category_id.value.value !== event.value.category_id ||
        use_marking.value !== event.value.use_marking ||
        (files.value.length > 0 && !event.value.detail_image) ||
        deleteDetailImage.value ||
        (session.value &&
            registrationClosed.value !== session.value.registration_closed)
    );
});

const isRequireApproveChanges = computedAsync(async () => {
    if (event.value.periodic !== periodic.value) {
        approveChangesModalText.value = `Вы изменили тип мероприятия ${
            periodic.value ? "на повторяющееся" : "на единоразовое"
        }.
            Это действие удалит все записи на мероприятие, которые уже были созданы. Вы уверены, что хотите продолжить?`;
        return true;
    }
    if (
        (event.value.start_date !== startDate.value ||
            event.value.end_date !== endDate.value) &&
        event.value.periodic
    ) {
        let startDateValue = new Date(startDate.value);
        let endDateValue = new Date(endDate.value);
        startDateValue.setHours(
            startDateValue.getHours() - startDateValue.getTimezoneOffset() / 60
        );
        endDateValue.setHours(
            endDateValue.getHours() - endDateValue.getTimezoneOffset() / 60
        );
        const removeCount =
            await EventService.getEventSessionsOutOfRangeCountEventsEventIdSessionsOutOfRangeGet(
                event.value.id,
                startDateValue.toISOString(),
                endDateValue.toISOString()
            );
        if (removeCount > 0) {
            approveChangesModalText.value = `Вы изменили даты мероприятия. Это действие удалит ${removeCount} cессий, которые не попадают в новый диапазон дат. Вы уверены, что хотите продолжить?`;
            return true;
        }
    }
    return false;
});
const setEventData = async (event) => {
    name.value = event.name;
    description.value = event.description;
    startDate.value = event.start_date.slice(0, periodic.value ? 10 : 16);
    endDate.value = event.end_date.slice(0, periodic.value ? 10 : 16);
    selectedFormat.value = event.online ? "online" : "offline";
    link.value = event.link;
    periodic.value = event.periodic;
    order.value = event.order;
    use_marking.value = event.use_marking;
    if (!event.periodic) {
        if (!session.value) {
            let eventSessions =
                await EventService.getEventSessionsEventsEventIdSessionsGet(
                    event.id
                );

            if (eventSessions.length > 0) {
                session.value = eventSessions[0];
                registrationClosed.value = session.value.registration_closed;
            }
        }
    } else {
        session.value = null;
    }
    if (event.city) {
        selectedCity.value = {
            label: event.city.name,
            value: event.city.id,
        };
    } else {
        selectedCity.value = null;
    }
    if (event.coordinates) {
        selectedLocation.value = {
            label: event.location,
            value: {
                latitude: event.coordinates.latitude,
                longitude: event.coordinates.longitude,
            },
        };
    } else {
        selectedLocation.value = null;
    }
    selectedTags.value = event.tags.map((tag) => {
        return {
            label: tag.name,
            value: tag.name,
        };
    });
    if (event.preview_image) {
        imageUrl.value = event.preview_image;
    }
    category_id.value = {
        label: event.category.name,
        value: event.category.id,
    };
    nameIsValid.value = true;
    tagsIsValid.value = true;
    categoriesIsValid.value = true;
    selectedLocationIsValid.value = true;
    LinkIsValid.value = true;
};
const prepareDates = (event) => {
    event.start_date = event.start_date.slice(0, event.periodic ? 10 : 16);
    event.end_date = event.end_date.slice(0, event.periodic ? 10 : 16);
    return event;
};

if (props.eventId) {
    let eventData = await EventService.getEventFullEventsEventIdFullGet(
        props.eventId
    );
    event.value = prepareDates(eventData);
    await setEventData(event.value);
}
watch(periodic, (value) => {
    if (!value) {
        if (startDate.value.length === 10) {
            startDate.value = startDate.value + "T00:00";
        }
        if (endDate.value.length === 10) {
            endDate.value = endDate.value + "T00:00";
        }
        if (endDate.value === startDate.value) {
            const newEnd = new Date(
                new Date(startDate.value).getTime() + 3600000
            );
            endDate.value = isoDateToString(newEnd.getTime());
        }
    } else {
        if (startDate.value.length === 16) {
            startDate.value = startDate.value.slice(0, 10);
        }
        if (endDate.value.length === 16) {
            endDate.value = endDate.value.slice(0, 10);
        }
        if (endDate.value === startDate.value) {
            const newEnd = new Date(
                new Date(startDate.value).getTime() + 86400000
            );
            endDate.value = isoDateToString(newEnd.getTime()).slice(0, 10);
        }
    }
});
const counterpartyId = event.value?.counterparty?.id || props.counterpartyId;
const counterparty =
    await CounterpartiesService.getCounterpartyCounterpartiesIdGet(
        counterpartyId
    );
watch(
    categoriesSearchTerm,
    async (value) => {
        categories.value = (
            await CategoriesService.getCategoriesCategoriesGet(
                counterparty.last_accepted_request.sphere.id,
                value
            )
        ).map((category) => ({
            label: category.name,
            value: category.id,
        }));
    },
    {
        immediate: true,
    }
);
const onMapReady = () => {
    if (event.value && event.value.coordinates) {
        L.marker(
            [
                event.value.coordinates.latitude,
                event.value.coordinates.longitude,
            ],
            {
                icon: createColoredMarkerIcon("red"),
            }
        ).addTo(map.value.leafletObject);
        map.value.leafletObject.setView(
            [
                event.value.coordinates.latitude,
                event.value.coordinates.longitude,
            ],
            13
        );
    }
};
if (!props.eventId) {
    try {
        mostPopularCity.value =
            await CounterpartiesService.getMostPopularCityCounterpartiesCounterpartyIdMostPopularCityGet(
                counterpartyId
            );
        selectedCity.value = {
            label: mostPopularCity.value.name,
            value: mostPopularCity.value.id,
        };
    } catch (e) {}
}
const buttonActive = computed(() => {
    return formIsValid.value && formIsChanged.value;
});
const { $toast } = useNuxtApp();
const save = async () => {
    if (!buttonActive.value) {
        return;
    }
    if (isRequireApproveChanges.value && !approveChanges.value) {
        approveChangesModalOpen.value = true;
        return;
    }
    if (
        session.value &&
        !session.value.registration_closed &&
        session.value.registration_closed !== registrationClosed.value &&
        rejectPendingRegistrations.value == null
    ) {
        rejectPendingRegistrationsModalOpened.value = true;
        return;
    }
    if (rejectPendingRegistrations.value !== null) {
        if (rejectPendingRegistrations.value) {
            await EventsSessionsService.rejectPendingEventSessionRegistrationEventsSessionsSessionIdRegistrationsRejectPendingPost(
                session.value.id
            );
        }
        rejectPendingRegistrations.value = null;
    }
    if (approveChanges.value) {
        approveChangesModalOpen.value = false;
        approveChanges.value = false;
    }
    if (event.value) {
        if (blobImage.value) {
            imageUrl.value = (
                await EventService.updateEventImageEventsEventIdImagePost(
                    event.value.id,
                    {
                        image: blobImage.value,
                    },
                    false
                )
            ).url;
            blobImage.value = null;
        }
        if (files.value.length > 0) {
            event.value.detail_image = (
                await EventService.updateEventImageEventsEventIdImagePost(
                    event.value.id,
                    {
                        image: files.value[0],
                    },
                    true
                )
            ).url;
            files.value = [];
        } else if (deleteDetailImage.value) {
            await EventService.deleteEventDetailImageEventsEventIdDetailImageDelete(
                event.value.id
            );
            deleteDetailImage.value = false;
        }
        if (!formIsChanged.value) {
            return;
        }
    }

    if (
        selectedCity.value &&
        typeof selectedCity.value?.value === "string" &&
        selectedCity.value.value.startsWith("create-")
    ) {
        let city = await GeoService.getCityGeoCitiesCityToCoordinatesGet(
            selectedCity.value.value.split("create-")[1]
        );
        selectedCity.value = {
            label: city.name,
            value: city.id,
        };
    }

    let startDateValue = new Date(startDate.value);
    let endDateValue = new Date(endDate.value);
    startDateValue.setHours(
        startDateValue.getHours() - startDateValue.getTimezoneOffset() / 60
    );
    endDateValue.setHours(
        endDateValue.getHours() - endDateValue.getTimezoneOffset() / 60
    );
    const eventData = {
        name: name.value,
        description: description.value,
        start_date: startDateValue.toISOString(),
        end_date: endDateValue.toISOString(),
        online: selectedFormat.value === "online",
        link: link.value,
        order: order.value,
        periodic: periodic.value,
        use_marking: use_marking.value,
        location:
            selectedFormat.value === "online"
                ? selectedCity.value.label
                : selectedLocation.value.label,

        latitude:
            selectedFormat.value === "online"
                ? null
                : selectedLocation.value.value.latitude,
        longitude:
            selectedFormat.value === "online"
                ? null
                : selectedLocation.value.value.longitude,
        city_id:
            selectedFormat.value === "online" ? selectedCity.value.value : null,
        tags: selectedTags.value.map((tag) => {
            if (tag.value.startsWith("create-")) {
                return tag.value.split("create-")[1];
            }
            return tag.value;
        }),
        category_id: category_id.value.value,
    };
    try {
        if (event.value) {
            let newData = await EventService.updateEventEventsEventIdPut(
                event.value.id,
                eventData
            );
            event.value = prepareDates(newData);
            await setEventData(event.value);
        } else {
            const requestData = {
                event: JSON.stringify(eventData),
                preview_image: blobImage.value,
            };
            if (files.value.length > 0) {
                requestData.detail_image = files.value[0];
            }
            await CounterpartiesService.createEventCounterpartiesCounterpartyIdEventsPost(
                counterpartyId,
                requestData
            );
            const router = useRouter();
            router.push({
                name: routesNames.lk.events,
                query: {
                    counterpartyId: counterpartyId,
                },
            });
        }
        if (session.value) {
            session.value =
                await EventsSessionsService.updateEventSessionEventsSessionsSessionIdPut(
                    session.value.id,
                    {
                        ...session.value,
                        registration_closed: registrationClosed.value,
                    }
                );
        }
    } catch (e) {
        $toast.error(HandleOpenApiError(e).message);
    }
};
const deleteEvent = async () => {
    await EventService.deleteEventEventsEventIdDelete(event.value.id);
    const router = useRouter();
    router.push({
        name: routesNames.lk.events,
        query: {
            counterpartyId,
        },
    });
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
    #teleport-button {
        display: flex;
        gap: 10px;
        flex-direction: column;
        &:empty {
            display: none;
        }
    }
    @include md(true) {
        grid-template-columns: 1fr;
    }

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
