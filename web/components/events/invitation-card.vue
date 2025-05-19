<template>
    <events-card
        :event="invitation.session.event"
        :to="{
            name: routesNames.eventsEventId,
            params: {
                event_id: invitation.session.event.id,
            },
        }"
        coverAsLink
    >
        <template #top>
            <div class="invitation-info">
                <UAvatar
                    :src="
                        incoming
                            ? invitation.from_user.avatar
                            : invitation.to_user.avatar
                    "
                    :alt="
                        incoming
                            ? invitation.from_user.name
                            : invitation.to_user.name
                    "
                    size="lg"
                />
                <div class="user-item-info">
                    <div class="name">
                        {{
                            incoming
                                ? invitation.from_user.name
                                : invitation.to_user.name
                        }}
                    </div>
                </div>
            </div>
        </template>
        <template #bottom>
            <UTabs
                v-if="incoming"
                color="neutral"
                :content="false"
                :items="[
                    {
                        label: 'Принять',
                        value: 'accepted',
                    },

                    {
                        label: 'Отклонить',
                        value: 'rejected',
                    },
                ]"
                v-model="status"
            />
            <app-button
                :active="invitation.status !== 'accepted'"
                v-else
                @click="removed = !removed"
                :outline="invitation.status !== 'accepted' && removed"
            >
                {{
                    invitation.status == "accepted"
                        ? "Приглашение принято"
                        : removed
                          ? "Пригласить снова"
                          : "Отменить приглашение"
                }}
            </app-button>
        </template>
    </events-card>
</template>
<script setup>
import { routesNames } from "@typed-router";
import { EventInvitationsService, EventsSessionsService } from "~/client";
const { invitation, incoming } = defineProps({
    invitation: {
        type: Object,
        required: true,
    },
    incoming: {
        type: Boolean,
        default: false,
    },
});
const status = ref(invitation.status);
const { $toast } = useNuxtApp();
watch(status, async (newStatus) => {
    if (incoming) {
        try {
            await EventInvitationsService.updateEventInvitationStatusEventsInvitationsEventInvitationIdStatusPut(
                invitation.id,
                {
                    status: newStatus,
                }
            );
        } catch (e) {
            console.error(e);
            $toast.error("Не удалось обновить статус приглашения");
        }
    }
});
const removed = ref(false);
const invitation_id = ref(invitation.id);
watch(removed, async (value) => {
    if (!incoming) {
        try {
            if (value) {
                await EventInvitationsService.deleteEventInvitationEventsInvitationsEventInvitationIdDelete(
                    invitation_id.value
                );
            } else {
                invitation_id.value = (
                    await EventsSessionsService.createEventInvitationEventsSessionsSessionIdInvitationsPost(
                        invitation.session.id,
                        invitation.to_user.id
                    )
                ).id;
            }
        } catch (e) {
            console.error(e);
        }
    }
});
</script>
<style scoped lang="scss">
.invitation-info {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px;
    border-radius: 10px;
    border: 1px solid $tertiary-bg;

    cursor: pointer;
    &:hover {
        border-color: $text-color;
    }
    .user-item-info {
        display: flex;
        flex-direction: column;
        gap: 5px;
        min-width: 0;

        .name {
            font-size: 16px;
            color: $text-color-secondary;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            max-width: 180px;
            display: block;
        }
    }
    .invite-button {
        font-size: 14px;
        color: white;
        margin-left: auto;
        cursor: pointer;
        padding: 3px 10px;
        background-color: $text-color;
        border-radius: 8px;
        border: 1px solid transparent;
        &:hover {
            background-color: $text-color-secondary;
        }

        &.invited {
            background-color: transparent;
            color: $text-color-secondary;
            border-color: $text-color-secondary;
        }
    }
}
</style>
