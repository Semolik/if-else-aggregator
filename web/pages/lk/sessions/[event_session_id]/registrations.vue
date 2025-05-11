<template>
    <div class="session-registrations-page">
        <div class="session-registrations-page-content">
            <UBreadcrumb :items="sections" class="hidden md:block" />
            <app-button
                :to="
                    event.periodic
                        ? {
                              name: routesNames.lk.sessionsEventSessionId,
                              params: { event_session_id: session.id },
                          }
                        : {
                              name: routesNames.lk.eventId.index,
                              params: { event_id: event.id },
                          }
                "
                class="mb-2 flex space-between items-center md:!hidden"
                active
            >
                Назад
            </app-button>
            <div class="page-head">Зарегистрированные участники</div>
            <app-input
                class="search-input"
                v-model="searchQuery"
                placeholder="Поиск участников"
                type="text"
                height="50px"
            />
            <div id="mobile-filters" class="mobile-filters"></div>
            <div class="results" v-auto-animate>
                <user-card
                    v-for="(registration, index) in searchResults"
                    :key="registration.user.id"
                    :user="registration.user"
                    class="user-card"
                    no-link
                >
                    <div class="flex flex-col">
                        <div
                            class="text-sm text-center"
                            v-if="registration.user.phone"
                        >
                            {{ registration.user.phone }}
                        </div>
                        <div
                            class="text-sm text-center"
                            v-if="registration.user.email"
                        >
                            {{ registration.user.email }}
                        </div>
                    </div>
                    <UTabs
                        color="neutral"
                        class="w-full"
                        :content="false"
                        size="xs"
                        :items="[
                            {
                                label: 'Принят',
                                value: 'accepted',
                            },

                            {
                                label: 'Отказано',
                                value: 'rejected',
                            },
                        ]"
                        @update:model-value="
                            (status) =>
                                updateStatus(
                                    registration,
                                    status,
                                    registration.status
                                )
                        "
                        v-model="searchResults[index].status"
                    />
                </user-card>
                <div v-if="!searchResults.length" class="empty-results">
                    <div class="text-lg text-gray-500">Ничего не найдено</div>
                </div>
            </div>
        </div>
        <div class="filters-wrapper">
            <ClientOnly>
                <teleport
                    v-if="mounted"
                    to="#mobile-filters"
                    :disabled="$viewport.isGreaterThan('xl')"
                >
                    <div class="filters">
                        <div
                            :class="[
                                'filters__item',
                                { active: selectedFilter === filter.value },
                            ]"
                            v-for="filter in filters"
                            :key="filter.value"
                            @click="
                                selectedFilter = filter.value;
                                resetPage();
                            "
                        >
                            {{ filter.name }}
                            <span class="count">
                                {{ stats[filter.value] }}
                            </span>
                        </div>
                    </div>
                </teleport>
            </ClientOnly>
        </div>
    </div>
</template>
<script setup>
import { routesNames } from "@typed-router";
import {
    EventsSessionsService,
    EventService,
    EventsSessionsRegistrationsService,
} from "~/client";
const { event_session_id } = useRoute().params;
const session =
    await EventsSessionsService.getEventSessionEventsSessionsSessionIdGet(
        event_session_id
    );
const event = await EventService.getEventFullEventsEventIdFullGet(
    session.event_id
);
const filters = ref([
    { name: "Все", value: "all" },
    { name: "Одобренные участники", value: "accepted" },
    { name: "Ожидают одобрения", value: "pending" },
    { name: "Отказано", value: "rejected" },
]);
const stats = ref(
    await EventsSessionsService.getEventSessionRegistrationStatsEventsSessionsSessionIdStatsGet(
        event_session_id
    )
);
const selectedFilter = ref(filters.value[0].value);
const searchQuery = ref("");
const mounted = ref(false);
onMounted(() => {
    mounted.value = true;
});
const updateStatus = async (registration, status, oldStatus) => {
    try {
        await EventsSessionsRegistrationsService.updateEventSessionRegistrationEventsSessionsRegistrationsRegistrationIdPut(
            registration.id,
            status
        );
    } catch (error) {
        console.error("Ошибка при обновлении статуса:", error);
    }
    stats.value[status] += 1;
    stats.value[oldStatus] -= 1;
};
const sections = computed(() => [
    {
        label: event.counterparty.last_accepted_request.name,
        to: {
            name: routesNames.lk.organizations.id.index,
            params: { id: event.counterparty.id },
        },
    },
    {
        label: "Мероприятия",
        to: {
            name: routesNames.lk.events,
            query: {
                counterpartyId: event.counterparty.id,
            },
        },
    },
    {
        label: event.name,
        to: {
            name: routesNames.lk.eventId.index,
            params: { event_id: event.id },
        },
    },

    ...(event.periodic
        ? [
              {
                  label: "Сессии",
                  to: {
                      name: routesNames.lk.eventId.eventIdSessions,
                      params: { event_id: event.id },
                  },
              },
              {
                  label: `Сессия ${new Date(
                      session.start_date
                  ).toLocaleTimeString([], {
                      year: "numeric",
                      month: "2-digit",
                      day: "2-digit",
                      hour: "2-digit",
                      minute: "2-digit",
                  })}`,
                  to: {
                      name: routesNames.lk.sessionsEventSessionId,
                      params: { event_session_id: session.id },
                  },
              },
          ]
        : []),
    {
        label: "Участники",
        to: {
            name: routesNames.lk.sessionsEventSessionIdRegistrations,
            params: { event_session_id: session.id },
        },
    },
]);

const hasMore = ref(true);
const isLoading = ref(false);
const searchResults = ref([]);
const page = ref(1);

const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data =
            await EventsSessionsService.getEventSessionRegistrationsEventsSessionsSessionIdRegistrationsGet(
                event_session_id,
                searchQuery.value,
                page.value,
                selectedFilter.value
            );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                searchResults.value = [];
            }
            hasMore.value = false;
            return;
        }
        searchResults.value =
            page.value === 1 ? data : [...searchResults.value, ...data];

        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
};

const resetPage = () => {
    page.value = 1;
    hasMore.value = true;
    loadMore();
};

onMounted(() => {
    useInfiniteScroll(
        document.querySelector(".default-layout__content"),
        () => loadMore(),
        {
            distance: 1080,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    );
});

watch(
    [searchQuery, selectedFilter],
    ([query, filter], [oldQuery, oldFilter]) => {
        if (filter !== oldFilter || query !== oldQuery) {
            resetPage();
        }
    }
);
</script>
<style scoped lang="scss">
.session-registrations-page {
    display: grid;
    grid-template-columns: 1fr 300px;
    padding: 10px;
    gap: 20px;
    width: 100%;
    @include sm(true) {
        gap: 10px;
    }
    @include xxl(true) {
        grid-template-columns: 1fr;
        padding: 0;
    }
    .results {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
        gap: 10px;
        padding-bottom: 20px;
        height: 100%;
        grid-template-rows: min-content;

        @include sm(true) {
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
        }

        .empty-results {
            grid-column: 1 / -1;
            display: flex;
            justify-content: center;
            align-items: center;
        }
    }
    .mobile-filters {
        &:empty {
            display: none;
        }
        display: flex;
        .filters {
            position: relative;
            flex-direction: row;
            flex-wrap: wrap;
            width: 100%;

            .filters__item {
                flex-grow: 1;
                padding: 8px 20px;
            }
        }
    }
    .page-head {
        font-size: 25px;
        font-weight: bold;
    }
    .session-registrations-page-content {
        display: flex;
        flex-direction: column;
        gap: 10px;
        width: 100%;
    }
    .filters {
        position: fixed;
        padding: 10px;
        border: 1px solid $border-color;
        border-radius: 10px;
        min-width: 300px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        height: min-content;
        .filters__item {
            padding: 10px;
            border-radius: 10px;
            cursor: pointer;
            user-select: none;
            display: flex;
            border: 1px solid $border-color;

            &.active {
                background-color: black;
                color: white;
                border-color: black;
            }
            .count {
                margin-left: auto;
            }

            &:not(.active):hover {
                background-color: rgba(0, 0, 0, 0.05);
            }
        }
    }
    .filters-wrapper {
        position: relative;
    }
}
</style>
