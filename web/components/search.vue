<template>
    <div
        :class="['search-container', { active: searchFocused }]"
        class=""
        ref="search"
    >
        <div class="search-palette">
            <div class="input-container">
                <div
                    class="icon-container"
                    @click="() => (searchFocused = false)"
                >
                    <Icon
                        :name="
                            searchFocused
                                ? 'material-symbols:close-rounded'
                                : 'ci:search-magnifying-glass'
                        "
                        class="icon"
                    ></Icon>
                </div>
                <input
                    v-model="searchQuery"
                    type="text"
                    placeholder="Поиск по мероприятиям, тегам и организациям..."
                    @focus="searchFocused = true"
                />
                <div class="filterTitle" @click="filtersOpen = !filtersOpen">
                    <span class="large-label"> Включить фильтры </span>
                    <span class="small-label"></span>
                    <USwitch
                        color="neutral"
                        v-model="filtersOpen"
                        @click.stop="() => {}"
                    />
                </div>
            </div>
        </div>
        <div
            :class="[
                'dropdown-menu-сontainer',
                { 'filters-open': filtersOpen },
            ]"
        >
            <div class="dropdown-menu">
                <div class="filter-item">
                    <div class="menu-label">Город</div>
                    <USelectMenu
                        v-model="selectedCity"
                        placeholder="Выберите город"
                        size="lg"
                        :search-input="{
                            placeholder: 'Поиск города',
                            icon: 'material-symbols:search',
                        }"
                        :items="cities"
                        label-key="name"
                        class="md:w-60"
                        color="neutral"
                    />
                </div>
                <div class="filter-item">
                    <div class="menu-label">Теги</div>
                    <USelectMenu
                        v-model="selectedTags"
                        :search-input="{
                            placeholder: 'Поиск тегов',
                            icon: 'material-symbols:search',
                        }"
                        placeholder="Выберите теги"
                        size="lg"
                        :items="tags"
                        label-key="name"
                        class="w-60"
                        multiple
                        color="neutral"
                    />
                </div>
                <div class="filter-item">
                    <div class="menu-label">Формат мероприятия</div>
                    <UTabs
                        color="neutral"
                        :content="false"
                        :items="formats"
                        class="w-80"
                        v-model="selectedFormatValue"
                    />
                </div>
                <div class="filter-item">
                    <div class="menu-label">Дата начала</div>
                    <UInput
                        v-model="startDate"
                        type="date"
                        size="xl"
                        color="neutral"
                    />
                </div>
                <div class="filter-item">
                    <div class="menu-label">Дата окончания</div>
                    <UInput
                        type="date"
                        size="xl"
                        color="neutral"
                        v-model="endDate"
                        :min="startDate"
                    />
                </div>
                <app-button
                    class="text-center pb-3 h-[40px] mb-[5px] whitespace-nowrap min-w-60 mt-auto ml-auto"
                    color="neutral"
                    variant="primary"
                    :active="filtersOpen"
                    @click="resetFilters"
                >
                    Сбросить фильтры
                </app-button>
            </div>
            <div
                :class="['results-container', { active: searchFocused }]"
                v-if="searchQuery || listResults.length"
            >
                <div class="markers">
                    <div
                        :class="['marker-item', markerKey]"
                        v-for="(marketValue, markerKey) in entityMarkers"
                    >
                        {{ marketValue }}
                    </div>
                </div>
                <div class="results-list">
                    <nuxt-link
                        :to="getLink(item)"
                        v-for="item in listResults"
                        :key="item.id"
                        :class="['result-item marker-item', item.entity_type]"
                    >
                        {{
                            item.entity_data.name ||
                            item.entity_data.last_accepted_request.name
                        }}
                    </nuxt-link>
                </div>
            </div>
        </div>

        <div
            class="global-placeholder"
            @click="
                () => {
                    searchFocused = false;
                    filtersOpen = false;
                }
            "
        ></div>
    </div>
</template>
<script setup>
import { TagsService, GeoService, SearchService } from "@/client";
import { routesNames } from "@typed-router";
import { useAppStateStore } from "~/stores/app-state";
import { storeToRefs } from "pinia";
const appStateStore = useAppStateStore();
const { searchFocused } = storeToRefs(appStateStore);
const cities = await appStateStore.getCities();

const filtersOpen = ref(false);
watch(searchFocused, (newVal) => {
    if (!newVal) {
        filtersOpen.value = false;
    }
});
const getLink = (item) => {
    if (item.entity_type === "event") {
        return {
            name: routesNames.eventsEventId,
            params: { event_id: item.id },
        };
    } else if (item.entity_type === "organization") {
        return {
            name: routesNames.organizationsOrganizationId,
            params: { organization_id: item.id },
        };
    } else if (item.entity_type === "tag") {
        return { name: routesNames.tagsTagId, params: { tag_id: item.id } };
    }
};
const listResults = ref([]);

const searchQuery = ref("");
const now = new Date();
now.setMinutes(0, 0, 0, 0);

const startDate = ref("");
const endDate = ref("");

const formats = ref([
    { label: "Не важно", value: "any" },
    { label: "Онлайн", value: "online" },
    { label: "Оффлайн", value: "offline" },
]);
const selectedFormatValue = ref(formats.value[0].value);

const tags = ref(await TagsService.getTagsTagsGet());
const selectedTags = ref([]);

const selectedCity = ref(null);

watch(filtersOpen, (newVal) => {
    if (newVal) {
        searchFocused.value = true;
        if (appStateStore.selectedCity) {
            selectedCity.value = appStateStore.selectedCity;
        }
    }
});
watch(startDate, (value) => {
    if (new Date(value) > new Date(endDate.value)) {
        const newEnd = new Date(
            new Date(value).getTime() + 24 * 60 * 60 * 1000
        );
        endDate.value = new Date(
            newEnd.getTime() - newEnd.getTimezoneOffset() * 60000
        )
            .toISOString()
            .split("T")[0];
    }
});
const entityLabels = {
    organization: "Организация",
    event: "Мероприятие",
    tag: "Тег",
};
const entityMarkers = computed(() => {
    if (filtersOpen.value) {
        return {
            event: "Мероприятие (при выборе фильтрации показываются только мероприятия)",
        };
    }
    if (!searchQuery.value.length && !listResults.value.length) {
        return entityLabels;
    }
    const allTypes = listResults.value.map((result) => result.entity_type);
    let labels = {};
    for (let label in entityLabels) {
        if (allTypes.includes(label)) {
            labels[label] = entityLabels[label];
        }
    }
    return labels;
});
const resetFilters = () => {
    selectedTags.value = [];
    startDate.value = "";
    endDate.value = "";
    selectedFormatValue.value = formats.value[0].value;
    filtersOpen.value = false;
};

watch(
    [
        searchQuery,
        selectedTags,
        selectedCity,
        selectedFormatValue,
        startDate,
        endDate,
        filtersOpen,
    ],
    async () => {
        const query = searchQuery.value.trim();
        if (!query && !filtersOpen.value) {
            listResults.value = [];
            return;
        }
        const params = {
            query: query,
            online:
                selectedFormatValue.value === "online"
                    ? true
                    : selectedFormatValue.value === "offline"
                      ? false
                      : null,
            tags_ids: selectedTags.value.length
                ? selectedTags.value.map((tag) => tag.id)
                : null,
            date_from: startDate.value
                ? new Date(startDate.value).toISOString()
                : null,
            date_to: endDate.value
                ? new Date(endDate.value).toISOString()
                : null,
            city_id: selectedCity.value ? selectedCity.value.id : null,
        };

        try {
            listResults.value = await SearchService.searchEntitiesSearchGet(
                params.query,
                params.online,
                params.tags_ids,
                params.date_from,
                params.date_to,
                params.city_id
            );

            listResults.value = listResults.value.map((item) => {
                if (item.entity_type === "event") {
                    item.entity_data.name = `${item.entity_data.name} (${item.entity_data.start_date.split("T")[0].split("-").reverse().join(".")}) - ${item.entity_data.tags
                        .map((tag) => tag.name)
                        .join(", ")}`;
                }
                return item;
            });
        } catch (error) {
            console.error("Search error:", error);
            listResults.value = [];
        }
    }
);
</script>
<style lang="scss" scoped>
.search-container {
    width: 100%;
    z-index: 3;
    position: relative;
    max-width: 100vw;

    .results-container,
    .search-palette {
        z-index: 4;
    }

    &.active {
        z-index: 10;

        @include md(true) {
            display: grid;
            align-items: center;
            position: absolute;
            top: 0;

            .input-container .icon-container {
                display: flex;
                justify-content: center;
                align-items: center;
                border-radius: 10px;
                margin-top: 5px;
                order: 2;
                background: #000;
                width: 35px !important;
                height: 35px !important;
                aspect-ratio: 1;
                margin-right: 20px;
            }

            .input-container .icon-container .icon {
                background: white;
                width: 20px !important;
                height: 20px !important;
            }

            .input-container input {
                padding: 0px 0px !important;
                margin-left: 0px !important;
                order: 0;
            }

            .input-container .filterTitle {
                order: 1;
            }
        }

        .global-placeholder {
            opacity: 1;
            pointer-events: auto;
        }

        .search-palette .input-container {
            .filterTitle span,
            input {
                color: $text-color;
            }
        }
    }

    .search-palette {
        position: relative;
        background-color: white;

        .input-container {
            display: flex;
            align-items: center;
            border-bottom: 1px solid $border-color;
            padding-left: 20px;
            background-color: white;
            transition: all 0.15s ease;

            .filterTitle {
                user-select: none;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 15px;

                span {
                    white-space: nowrap;
                    color: $text-color-tertiary;
                }

                .small-label {
                    font-size: 12px;
                }

                @include md(true) {
                    gap: 5px;
                    padding-right: 10px;

                    .large-label {
                        display: none;
                    }

                    flex-direction: column;
                }

                @include md {
                    padding-right: 20px;

                    .small-label {
                        display: none;
                    }
                }
            }

            .icon {
                color: black;
                width: 28px;
                height: 28px;
            }

            input {
                border: none;
                outline: none;
                margin: 14px;
                font-size: 16px;
                height: 40px;
                padding: 0 15px;
                color: $text-color-tertiary;
                width: 100%;

                &::placeholder {
                    color: #aaa;
                }
            }
        }
    }

    $dropdown-menu-height: 90px;

    & {
        --dropdown-menu-height: 90px;
    }

    @include md(true) {
        & {
            --dropdown-menu-height: 60px;
        }
    }

    .dropdown-menu-сontainer {
        position: relative;
        width: 100%;
        z-index: 2;

        &.filters-open {
            .dropdown-menu {
                top: 0;
            }

            .results-container.active {
                top: calc(100% + var(--dropdown-menu-height));
            }
        }

        .dropdown-menu {
            position: absolute;
            top: calc(-1 * var(--dropdown-menu-height));
            width: 100%;
            left: 0;
            height: var(--dropdown-menu-height);
            transition: top 0.15s ease;
            padding: 10px;
            gap: 20px;
            background-color: white;
            display: flex;
            border-bottom: 1px solid $border-color;
            overflow-y: hidden;

            &::-webkit-scrollbar {
                max-height: 8px;
            }

            @include md {
                overflow-x: auto;
                gap: 10px;

                &::-webkit-scrollbar {
                    display: none;
                }
            }

            @include md(true) {
                &::-webkit-scrollbar {
                    display: none;
                }
            }

            .filter-item {
                display: flex;
                flex-direction: column;
                gap: 5px;

                .menu-label {
                    font-size: 14px;
                    color: $text-color;
                    font-weight: 600;

                    @include md(true) {
                        display: none;
                    }
                }
            }
        }

        .results-container {
            padding: 20px;
            position: absolute;
            top: -60px;
            left: 0;
            gap: 20px;
            display: flex;
            flex-direction: column;
            width: 100%;
            background-color: white;
            transition: all 0.15s ease;
            overflow: hidden;
            height: 60px;
            border-bottom: 1px solid $border-color;
            .marker-item {
                &::before {
                    content: "";
                    display: inline-block;
                    width: 10px;
                    height: 10px;
                    border-radius: 50%;
                    margin-right: 5px;
                }

                &.event::before {
                    background-color: hsl(160, 100%, 60%);
                }

                &.tag::before {
                    background-color: hsl(281, 100%, 60%);
                }

                &.organization::before {
                    background-color: hsl(204, 100%, 60%);
                }
            }
            .markers {
                display: flex;
                gap: 20px;

                .marker-item {
                    font-size: 14px;
                }
            }

            &.active {
                top: 0;
                height: min-content;
            }

            .results-list {
                display: flex;
                flex-direction: column;
                flex-wrap: wrap;
                gap: 10px;
                overflow-y: auto;

                &::-webkit-scrollbar {
                    max-height: 8px;
                }

                @include md(true) {
                    flex-direction: column;
                    &::-webkit-scrollbar {
                        display: none;
                    }
                }

                .result-item {
                    padding: 10px 20px;
                    border: 1px solid $text-color-tertiary;
                    border-radius: 10px;
                    &:hover {
                        background-color: $text-color;
                        color: white;
                    }
                }
            }
        }
    }

    .global-placeholder {
        position: fixed;
        background-color: rgba(0, 0, 0, 0.5);
        opacity: 0;
        pointer-events: none;
        transition: all 0.15s ease;
        inset: 0;
        z-index: 1;
    }
}
</style>
