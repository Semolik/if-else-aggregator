<template>
    <UModal v-model:open="selectCityModalOpen" title="Выберите город">
        <template #body>
            <div class="city-select">
                <app-input v-model="search" placeholder="Поиск города" />
                <div class="cities">
                    <div
                        v-for="city in filteredCities"
                        :key="city.id"
                        class="city"
                        @click="
                            () => {
                                appStateStore.setCity(city);
                                selectCityModalOpen = false;
                            }
                        "
                    >
                        {{ city.name }}
                    </div>
                </div>
            </div>
        </template>
    </UModal>
</template>
<script setup>
import { useAppStateStore } from "~/stores/app-state";
import { storeToRefs } from "pinia";
const appStateStore = useAppStateStore();
const { selectCityModalOpen } = storeToRefs(appStateStore);
const cities = await appStateStore.getCities();
if (!appStateStore.city_id) {
    selectCityModalOpen.value = true;
}
const search = ref("");
const filteredCities = computed(() => {
    return cities.filter((city) => {
        if (!search.value) {
            return true;
        }
        return city.name.toLowerCase().includes(search.value.toLowerCase());
    });
});
</script>
<style lang="scss" scoped>
.city-select {
    display: flex;
    flex-direction: column;
    gap: 10px;
    .cities {
        display: flex;
        flex-direction: column;
        gap: 5px;
        .city {
            border: 1px solid $border-color;
            padding: 10px;
            border-radius: 10px;
            cursor: pointer;

            &:hover {
                border-color: $text-color;
            }
        }
    }
}
</style>
