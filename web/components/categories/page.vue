<template>
    <div class="categories-page">
        <div
            :class="['categories-page-results', { empty: !allResults.length }]"
        >
            <CategoriesDeleteModal
                v-model="deleteCategoryModalOpen"
                :category-id="parentId"
                v-if="parentId"
                @deleteCategory="onDelete"
            />
            <div class="category-info">
                <div class="name" v-if="parent">
                    {{ parent.name }}
                </div>
                <div class="description" v-if="parent">
                    {{ parent.description }}
                </div>
                <div class="actions">
                    <app-button
                        active
                        class="action"
                        v-if="parent"
                        :to="{
                            name: routesNames.lk.categoriesIdEdit,
                            params: { id: parent.id },
                        }"
                    >
                        Изменить текущую категорию
                    </app-button>
                    <app-button
                        active
                        class="action"
                        v-if="!parent || (parent && !parent.parent_id)"
                        :to="{
                            name: routesNames.lk.categoriesCreate,
                            query: { parent_id: parentId || null },
                        }"
                    >
                        Добавить новую
                        {{ parent ? "подкатегорию" : "категорию" }}
                    </app-button>
                    <app-button
                        active
                        class="action"
                        v-if="parent"
                        @click="deleteCategoryModalOpen = true"
                    >
                        Удалить категорию
                    </app-button>
                </div>
            </div>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск"
                type="text"
                height="50px"
            />
            <div class="results" v-auto-animate>
                <nuxt-link
                    v-for="category in allResults"
                    :key="category.id"
                    :to="{
                        name: category.parent_id
                            ? routesNames.lk.categoriesIdEdit
                            : routesNames.lk.categoriesId,
                        params: { id: category.id },
                    }"
                    :class="[
                        'category-card',
                        { 'no-subcategories': !category.subcategories_count },
                    ]"
                >
                    <div class="name">
                        {{ category.name }}
                    </div>
                    <div
                        class="subcategories_count"
                        v-if="category.subcategories_count"
                    >
                        {{ category.subcategories_count }}
                        {{
                            usePluralize(category.subcategories_count, [
                                "подкатегория",
                                "подкатегории",
                                "подкатегорий",
                            ])
                        }}
                    </div>
                </nuxt-link>

                <div v-if="!allResults.length" class="empty-results">
                    <div class="text-lg text-gray-500">Ничего не найдено</div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { CategoriesService } from "@/client";
import { routesNames } from "@typed-router";
const searchQuery = ref("");
const allResults = ref([]);
const { parentId } = defineProps({
    parentId: {
        type: String,
        required: false,
    },
});
const parent = ref(null);
if (parentId) {
    parent.value =
        await CategoriesService.getCategoryCategoriesCategoryIdGet(parentId);
}
watch(
    searchQuery,
    async (value) => {
        allResults.value = await CategoriesService.getCategoriesCategoriesGet(
            parentId || null,
            searchQuery.value
        );
    },
    {
        immediate: true,
    }
);
const deleteCategoryModalOpen = ref(false);
const onDelete = () => {
    const router = useRouter();
    router.push({
        name: routesNames.lk.categories,
    });
    deleteCategoryModalOpen.value = false;
};
</script>
<style lang="scss" scoped>
.categories-page {
    padding: 10px;
    gap: 20px;
    width: 100%;

    .categories-page-results {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;

        &.empty {
            height: 100%;
        }
        .category-info {
            display: flex;
            flex-direction: column;
            gap: 10px;

            .name {
                font-size: 20px;
                font-weight: 600;
            }
            .description {
                font-size: 14px;
            }

            .actions {
                width: 100%;
                display: flex;
                gap: 10px;
                > * {
                    flex-grow: 1;
                }

                @include sm(true) {
                    flex-direction: column;
                }
            }
        }

        .search-input {
            width: 100%;
        }

        .results {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 10px;
            padding-bottom: 20px;
            height: 100%;

            .empty-results {
                height: 100%;
                grid-column: 1 / -1;
                grid-row: 1 / -1;
                display: flex;
                justify-content: center;
                align-items: center;
            }

            .category-card {
                display: flex;
                flex-direction: column;
                gap: 10px;
                padding: 20px 10px;
                border-radius: 10px;
                border: 1px solid $border-color;
                &.no-subcategories {
                    text-align: center;
                    @include flex-center;
                }
                &:hover {
                    border-color: black;
                }
            }
        }
    }
}
</style>
