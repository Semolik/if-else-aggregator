<template>
    <div class="event-page-users">
        <UBreadcrumb :items="sections" />
        <div class="head-line">
            <div class="name">Участники мероприятия {{ event.name }}</div>
        </div>
        <div class="users">
            <div class="results" v-auto-animate>
                <user-card
                    v-for="registration in EventUsers"
                    :key="registration.id"
                    :user="registration.user"
                >
                    <div class="field" v-if="registration.user.email">
                        {{ registration.user.email }}
                    </div>
                    <div class="field" v-if="registration.user.phone">
                        {{ registration.user.phone }}
                    </div>
                </user-card>
                <div v-if="!EventUsers.length" class="empty-results">
                    <div class="text-lg text-gray-500">
                        У вашего мероприятия пока нет участников
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
<script setup>
import { EventService } from "~/client";
import { routesNames } from "@typed-router";

const { event_id } = useRoute().params;
const sections = [
    ...inject("sections"),
    {
        label: "Участники мероприятия",
        to: { name: routesNames.lk.eventId.eventIdUsers, params: { event_id } },
    },
];
const event = await EventService.getEventFullEventsEventIdFullGet(event_id);
const EventUsers = ref([]);
const page = ref(1);
const hasMore = ref(true);
const isLoading = ref(false);
const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const users = await EventService.getEventUsersEventsEventIdUsersGet(
            event_id,
            page.value
        );

        if (!users || users.length === 0) {
            hasMore.value = false;
            return;
        }
        EventUsers.value = [...EventUsers.value, ...users];
        page.value++;
    } catch (error) {
        console.error("Ошибка при загрузке данных:", error);
        hasMore.value = false;
    } finally {
        isLoading.value = false;
    }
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
</script>
<style lang="scss" scoped>
.event-page-users {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 10px;
    min-height: 100%;
    width: 100%;
    .head-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        .name {
            font-size: 24px;
            font-weight: 600;
            color: $text-color-secondary;
            margin-bottom: 10px;
        }
    }
    .users {
        display: flex;
        flex-direction: column;
        gap: 10px;
        min-height: 100%;
        .results {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
            gap: 10px;
            padding-bottom: 20px;
            min-height: 100%;
            &:not(:has(.empty-results)) {
                grid-template-rows: min-content;
            }
        }

        .empty-results {
            min-height: 100%;
            grid-column: 1 / -1;
            display: flex;
            justify-content: center;
            align-items: center;
        }
    }
}
</style>
