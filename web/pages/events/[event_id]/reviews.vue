<template>
    <div class="reviews-block flex gap-[10px] p-[20px] flex-col">
        <UBreadcrumb :items="sectionsBreadcrumb" class="breadcrumb" />
        <div class="event-name text-3xl flex gap-[20px] text-black font-black">
            Отзывы о мероприятии: «{{ event.name }}»
        </div>
        <div class="event-info flex gap-[20px]">
            <div>
                {{ event.category.name }}
            </div>
            <div>
                Рейтинг: {{ event.rating }}
                <Icon name="material-symbols:star" />
            </div>
            <div>
                {{ event.reviews_count }}
                {{
                    usePluralize(event.reviews_count, [
                        "отзыв",
                        "отзыва",
                        "отзывов",
                    ])
                }}
            </div>
        </div>
        <div class="hr flex flex-col"></div>
        <div class="comments-block">
            <Comment
                v-model:comment="comments[index]"
                @delete="() => handleDelete(comment)"
                v-for="(comment, index) in comments"
                :edit="authStore.userData?.id == comment.user.id"
            />
        </div>
    </div>
</template>
<script setup>
import { EventService } from "~/client";
import { useAuthStore } from "~/stores/auth";
import { routesNames } from "@typed-router";
const { event_id } = useRoute().params;
const event = await EventService.getEventEventsEventIdGet(event_id);
const hasMore = ref(true);
const authStore = useAuthStore();
const isLoading = ref(false);
const comments = ref([]);
const page = ref(1);
const handleDelete = (comment) => {
    comments.value = comments.value.filter((item) => item.id !== comment.id);
};
const loadMore = async () => {
    if (!hasMore.value || isLoading.value) return;

    try {
        isLoading.value = true;
        const data = await EventService.getEventReviewsEventsEventIdReviewsGet(
            event_id,
            page.value
        );

        if (!data || data.length === 0) {
            if (page.value === 1) {
                comments.value = [];
            }
            hasMore.value = false;
            return;
        }
        comments.value = page.value === 1 ? data : [...comments.value, ...data];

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
        document.querySelector(".default-layout"),
        () => loadMore(),
        {
            distance: 1080,
            canLoadMore: () => hasMore.value && !isLoading.value,
        }
    );
});

const sectionsBreadcrumb = [
    {
        label: event.counterparty.last_accepted_request.name,
        to: {
            name: routesNames.organizationsOrganizationId,
            params: { organization_id: event.counterparty.id },
        },
    },
    {
        label: event.name,
        to: {
            name: routesNames.eventsEventId,
            params: { event_id: event.id },
        },
    },
    { label: "Комментарии" },
];
</script>
<style lang="scss">
.hr::after {
    width: 100%;
    height: 1px;
    content: "";
    display: block;
    background: #00000012;
}
</style>
