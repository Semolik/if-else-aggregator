/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_update_event_invitation_status_events_invitations__event_invitation_id__status_put } from '../models/Body_update_event_invitation_status_events_invitations__event_invitation_id__status_put';
import type { EventInvitationRead } from '../models/EventInvitationRead';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventInvitationsService {
    /**
     * Create Event Invitation
     * @param sessionId
     * @param toUserId
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static createEventInvitationEventsInvitationsPost(
        sessionId: string,
        toUserId: string,
    ): CancelablePromise<EventInvitationRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/invitations',
            query: {
                'session_id': sessionId,
                'to_user_id': toUserId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Invitations
     * @param page
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static getEventInvitationsEventsInvitationsGet(
        page: number = 1,
    ): CancelablePromise<Array<EventInvitationRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/invitations',
            query: {
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Invitation
     * @param eventInvitationId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventInvitationEventsInvitationsEventInvitationIdDelete(
        eventInvitationId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/invitations/{event_invitation_id}',
            path: {
                'event_invitation_id': eventInvitationId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event Invitation Status
     * @param eventInvitationId
     * @param formData
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static updateEventInvitationStatusEventsInvitationsEventInvitationIdStatusPut(
        eventInvitationId: string,
        formData: Body_update_event_invitation_status_events_invitations__event_invitation_id__status_put,
    ): CancelablePromise<EventInvitationRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/events/invitations/{event_invitation_id}/status',
            path: {
                'event_invitation_id': eventInvitationId,
            },
            formData: formData,
            mediaType: 'application/x-www-form-urlencoded',
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
