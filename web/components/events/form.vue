<template>
    <app-form full-height max-width="1000px">
        <div class="form-content-container">
            <div class="left">
                <appInputImage
                    :aspect-ratio="16 / 9"
                    :image-url="imageUrl"
                    @file="(file) => (blobImage = file)"
                    borderRadius="10px"
                />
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
                            class="w-full h-[40px]"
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
                            class="w-full h-[40px]"
                            color="neutral"
                            v-model:search-term="categoriesSearchTerm"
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
                        class="w-full h-[40px]"
                        color="neutral"
                        v-model:search-term="citiesSearchTerm"
                        :search-input="{
                            placeholder: 'Поиск города',
                        }"
                    />
                </div>
                <LMap
                    v-else
                    ref="map"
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
            </div>
        </div>
    </app-form>
</template>
<script setup>
import { CitiesService, TagsService, CategoriesService } from "~/client";
const { counterpartyId } = defineProps({
    counterpartyId: {
        type: String,
        required: true,
    },
});
const citiesAll = await CitiesService.getCitiesCitiesGet();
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

const online = ref(false);
const location = ref("");
const coordinates = ref({
    lat: null,
    lng: null,
});
const tags = ref([]);
const tagsSearchTerm = ref("");
const selectedTags = ref([]);
watch(
    tagsSearchTerm,
    async (value) => {
        tags.value = (await TagsService.getTagsTagsGet(value)).map((tag) => ({
            label: tag.name,
            value: tag.id,
        }));
    },
    {
        immediate: true,
    }
);
const city_id = ref(null);
const cities = ref([]);
const citiesSearchTerm = ref("");
watch(
    citiesSearchTerm,
    async (value) => {
        var filteredCities = citiesAll
            .filter((city) =>
                value ? city.name.toLowerCase().includes(value) : true
            )
            .map((city) => ({
                label: city.name,
                value: city.id,
            }));
        if (filteredCities.length > 0) {
            cities.value = filteredCities;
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
</script>
<style>
.format-selector .bg-\(--ui-bg-elevated\) {
    background-color: white;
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
        height: min-content;
    }
    .right {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
    }
}
</style>
