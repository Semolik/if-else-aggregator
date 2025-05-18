<template>
    <div class="organization-page" ref="scrollContainer">
        <div class="organization-block">
            <div class="organization-head">
                <div class="flex gap-2 flex-wrap">
                    <UBadge color="success"> Организатор </UBadge>
                    <nuxt-link
                        class="flex"
                        :to="{
                            name: routesNames.spheresSphereId,
                            params: {
                                sphere_id:
                                    organization.last_accepted_request.sphere
                                        .id,
                            },
                        }"
                    >
                        <UBadge color="neutral">
                            {{ organization.last_accepted_request.sphere.name }}
                        </UBadge>
                    </nuxt-link>
                    <UBadge
                        class="whitespace-nowrap"
                        :color="
                            organization.rating > 4
                                ? 'success'
                                : organization.rating > 2.5
                                  ? 'warning'
                                  : 'error'
                        "
                    >
                        Рейтинг: {{ organization.rating }}
                    </UBadge>
                </div>
                <div class="line">
                    <div class="organization-name">
                        {{ organization.last_accepted_request.name }}
                    </div>
                    <div class="actions">
                        <div
                            :class="['toggle-icon', { active: is_favorite }]"
                            v-click-logined="toggleFavorite"
                        >
                            <div class="incons-wrapper">
                                <Icon
                                    name="material-symbols:favorite"
                                    class="active"
                                />
                                <Icon
                                    name="material-symbols:favorite-outline"
                                    class="inactive"
                                />
                            </div>
                        </div>
                        <div
                            :class="['toggle-icon', { active: is_subscribed }]"
                            v-click-logined="toggleSubscribe"
                        >
                            <div class="incons-wrapper">
                                <Icon
                                    name="material-symbols:notifications"
                                    class="inactive"
                                />
                                <Icon
                                    name="material-symbols:notifications-active"
                                    class="active"
                                />
                            </div>
                        </div>
                        <nuxt-link
                            class="action"
                            v-if="authStore.isModeratorOrAdmin"
                            :to="{
                                name: routesNames.lk.organizations.id.index,
                                params: {
                                    id: organization.id,
                                },
                            }"
                        >
                            <div class="incons-wrapper">
                                <Icon name="material-symbols:edit" />
                            </div>
                        </nuxt-link>
                    </div>
                </div>
                <div
                    class="description"
                    v-if="organization.contacts.description"
                >
                    {{ organization.contacts.description }}
                </div>
                <div class="organization-contacts">
                    <div class="socials">
                        <a
                            v-if="organization.contacts.email"
                            :href="`tel:${organization.contacts.phone}`"
                            class="social-circle phone"
                            title="Телефон"
                        >
                            <Icon name="mdi:phone" width="24" height="24" />
                        </a>
                        <a
                            v-if="organization.contacts.email"
                            :href="`mailto:${organization.contacts.email}`"
                            class="social-circle email"
                            title="Email"
                        >
                            <Icon name="mdi:email" width="24" height="24" />
                        </a>
                        <a
                            :href="organization.contacts.website"
                            v-if="organization.contacts.website"
                            class="social-circle website"
                            target="_blank"
                            title="Website"
                        >
                            <Icon
                                name="material-symbols:language"
                                width="24"
                                height="24"
                            />
                        </a>

                        <a
                            v-if="organization.contacts.vk"
                            :href="organization.contacts.vk"
                            class="social-circle vk"
                            target="_blank"
                            title="VK"
                        >
                            <Icon
                                name="mdi:vk"
                                width="32"
                                height="32"
                                color="white"
                            />
                        </a>
                        <a
                            v-if="organization.contacts.telegram"
                            :href="organization.contacts.telegram"
                            class="social-circle telegram"
                            target="_blank"
                            title="Telegram"
                        >
                            <Icon
                                name="mdi:telegram"
                                width="32"
                                height="32"
                                color="white"
                            />
                        </a>

                        <a
                            v-if="organization.contacts.ok"
                            :href="organization.contacts.ok"
                            class="social-circle ok"
                            target="_blank"
                            title="OK"
                        >
                            <Icon
                                name="mdi:odnoklassniki"
                                width="24"
                                height="24"
                            />
                        </a>
                        <a
                            v-if="organization.contacts.whatsapp"
                            :href="`https://wa.me/${organization.contacts.whatsapp}`"
                            class="social-circle whatsapp"
                            target="_blank"
                            title="WhatsApp"
                        >
                            <Icon name="mdi:whatsapp" width="24" height="24" />
                        </a>
                    </div>
                </div>
            </div>
            <div class="search-line">
                <app-input
                    v-model="searchQuery"
                    placeholder="Поиск по мероприятиям"
                    type="text"
                />
                <USelect
                    v-model="searchMode"
                    :items="items"
                    class="min-w-[130px]"
                />
            </div>
            <app-button
                active
                class="action"
                :to="{
                    name: routesNames.lk.eventsNew,
                    query: { counterpartyId: organization_id },
                }"
                v-if="authStore.isModeratorOrAdmin"
            >
                Создать новое мероприятие
            </app-button>
            <div class="organization-events" v-auto-animate>
                <div v-if="events.length === 0" class="no-events">
                    Нет мероприятий
                </div>
                <div class="results" v-auto-animate>
                    <events-card
                        v-for="event in events"
                        :key="event.id"
                        :event="event"
                        :to="{
                            name: routesNames.eventsEventId,
                            params: { event_id: event.id },
                        }"
                    />
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { CounterpartiesService, EventService } from "@/client";
import { routesNames } from "@typed-router";
import { useAuthStore } from "~/stores/auth";
const { organization_id } = useRoute().params;
const authStore = useAuthStore();
const { $toast } = useNuxtApp();
onMounted(async () => {
    await CounterpartiesService.createCounterpartyViewCounterpartiesIdViewsPost(
        organization_id
    );
});
const organization = ref(
    await CounterpartiesService.getCounterpartyCounterpartiesIdGet(
        organization_id
    )
);

useSeoMeta({
    title: organization.value.last_accepted_request.name,
});
const is_favorite = ref(organization.value.is_favorite);
const is_subscribed = ref(organization.value.is_subscribed);
const toggleSubscribe = async () => {
    try {
        is_subscribed.value =
            await CounterpartiesService.updateCounterpartySubscriptionStatusCounterpartiesCounterpartyIdSubscribePut(
                organization_id,
                !is_subscribed.value
            );
        if (is_subscribed.value) {
            $toast.success("Вы подписались на уведомления");
        } else {
            $toast.warning("Вы отписались от уведомлений");
        }
    } catch (error) {
        $toast.error(HandleOpenApiError(e).message);
    }
};

const toggleFavorite = async () => {
    try {
        is_favorite.value =
            await CounterpartiesService.setFavoriteStatusCounterpartiesCounterpartyIdFavoriteStatusPut(
                organization_id,
                !is_favorite.value
            );
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
    }
};
const events = ref([]);
const hasMore = ref(true);
const isLoading = ref(false);
const page = ref(1);
const searchQuery = ref("");
const searchMode = ref("all");
const items = [
    { label: "Все", value: "all" },
    { label: "Предстоящие", value: "upcoming" },
    { label: "Прошедшие", value: "past" },
];
const scrollContainer = ref(null);
const loadMore = async (replace) => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data =
            await CounterpartiesService.getEventsCounterpartiesCounterpartyIdEventsGet(
                organization_id,
                page.value,
                searchQuery.value,
                searchMode.value
            );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                events.value = [];
            }
            hasMore.value = false;
            return;
        }
        if (replace) {
            events.value = data;
        } else {
            events.value = [...events.value, ...data];
        }
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};
let resetScroll = false;
const resetedState = ref(false);
onMounted(() => {
    resetScroll = useInfiniteScroll(
        scrollContainer,
        (e) => {
            if (resetedState.value) {
                resetedState.value = false;
                loadMore(true);
            } else {
                loadMore(false);
            }
        },
        {
            distance: 1000,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    ).reset;
});

watch([searchQuery, searchMode], (newValue) => {
    page.value = 1;
    hasMore.value = true;
    resetedState.value = true;
    resetScroll();
});
watch(
    () => authStore.logined,
    async (newValue) => {
        organization.value =
            await CounterpartiesService.getCounterpartyCounterpartiesIdGet(
                organization_id
            );
        is_favorite.value = organization.value.is_favorite;
    }
);
</script>
<style scoped lang="scss">
.organization-page {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    width: 100%;
    align-items: center;

    @include md(true) {
        padding: 10px;
    }

    .organization-block {
        display: flex;
        flex-direction: column;
        gap: 10px;
        max-width: 1000px;
        width: 100%;
        .search-line {
            display: flex;
            gap: 10px;
            @include sm(true) {
                flex-direction: column;
            }
        }
        .organization-head {
            display: flex;
            flex-direction: column;
            gap: 10px;

            .line {
                display: flex;
                align-items: center;
                gap: 10px;
                justify-content: space-between;

                @include sm(true) {
                    flex-direction: column;
                    align-items: flex-start;
                }

                .organization-name {
                    font-size: 24px;
                    font-weight: bold;
                    color: #333;
                }
                .actions {
                    display: flex;
                    gap: 10px;
                    .action .incons-wrapper .iconify {
                        opacity: 1 !important;
                    }
                }
                .action,
                .toggle-icon {
                    width: 35px;
                    height: 35px;
                    border-radius: 8px;

                    display: flex;
                    justify-content: center;
                    align-items: center;
                    cursor: pointer;

                    &.active .incons-wrapper {
                        .active {
                            opacity: 1;
                        }
                        .inactive {
                            opacity: 0;
                        }
                    }
                    &:not(.active) .incons-wrapper {
                        .active {
                            opacity: 0;
                        }
                        .inactive {
                            opacity: 1;
                        }
                    }

                    .incons-wrapper {
                        width: 100%;
                        height: 100%;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                        position: relative;
                        .iconify {
                            position: absolute;
                            top: 0;
                            left: 0;
                            width: 100%;
                            height: 100%;
                            color: black;
                            opacity: 0;
                        }
                    }
                }
            }
            .description {
                font-size: 16px;
                color: #666;
                margin-bottom: 10px;
            }

            .organization-address {
                font-size: 16px;
                color: #555;
            }

            .organization-contacts {
                display: flex;
                flex-direction: column;
                gap: 5px;
                font-size: 14px;
                color: #333;

                .socials {
                    display: flex;
                    gap: 10px;

                    .social-circle {
                        width: 40px;
                        height: 40px;
                        border-radius: 50%;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                        background-color: #ddd;
                        transition: background-color 0.3s ease;
                        cursor: pointer;
                        .iconify {
                            width: 20px;
                            height: 20px;
                            color: black;
                        }

                        &:hover {
                            background-color: #ccc;
                        }

                        &.vk {
                            background-color: #4a76a8;
                            .iconify {
                                color: white;
                            }
                            &:hover {
                                background-color: color-mix(
                                    in srgb,
                                    #4a76a8,
                                    black 10%
                                );
                            }
                        }

                        &.telegram {
                            background-color: #0088cc;
                            .iconify {
                                color: white;
                            }
                            &:hover {
                                background-color: color-mix(
                                    in srgb,
                                    #0088cc,
                                    black 10%
                                );
                            }
                        }

                        &.ok {
                            background-color: #f4731c;
                            .iconify {
                                color: white;
                            }
                            &:hover {
                                background-color: color-mix(
                                    in srgb,
                                    #f4731c,
                                    black 10%
                                );
                            }
                        }

                        &.whatsapp {
                            background-color: #25d366;
                            .iconify {
                                color: white;
                            }
                            &:hover {
                                background-color: color-mix(
                                    in srgb,
                                    #25d366,
                                    black 10%
                                );
                            }
                        }
                    }
                }
            }
        }

        .organization-events {
            .no-events {
                font-size: 16px;
                color: #999;
                text-align: center;
            }

            .results {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
                gap: 10px;
                overflow: hidden;
                &:not(:has(:empty)) {
                    grid-template-rows: min-content;
                }
                .events-card {
                    border: 1px solid #ddd;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
                    transition: transform 0.3s ease;

                    &:hover {
                        transform: translateY(-5px);
                    }
                }
            }
        }
    }
}
</style>
