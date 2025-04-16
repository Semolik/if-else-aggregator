/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_update_event_invitation_status_events_invitations__event_invitation_id__status_put } from '../models/Body_update_event_invitation_status_events_invitations__event_invitation_id__status_put';
import type { EventInvitationRead } from '../models/EventInvitationRead';
import type { EventInviteStatus } from '../models/EventInviteStatus';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventInvitationsService {
    /**
     * Create Event Invitation
     * @param eventId
     * @param toUserId
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static createEventInvitationEventsInvitationsPost(
        eventId: string,
        toUserId: string,
    ): CancelablePromise<EventInvitationRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/invitations',
            query: {
                'event_id': eventId,
                'to_user_id': toUserId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Invitations
     * @param status Фильтр по статусу приглашения
     * @param page
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static getEventInvitationsEventsInvitationsGet(
        status?: EventInviteStatus,
        page: number = 1,
    ): CancelablePromise<Array<EventInvitationRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/invitations',
            query: {
                'status': status,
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
     * Get Sent Event Invitations
     * @param page
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static getSentEventInvitationsEventsInvitationsSentGet(
        page: number = 1,
    ): CancelablePromise<Array<EventInvitationRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/invitations/sent',
            query: {
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Invitations Users
     * @param eventId
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static getEventInvitationsUsersEventsInvitationsEventIdGet(
        eventId: string,
    ): CancelablePromise<Array<EventInvitationRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/invitations/{event_id}',
            path: {
                'event_id': eventId,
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
    /**
     * Set Event Invitation Viewed
     * @param eventInvitationId
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static setEventInvitationViewedEventsInvitationsEventInvitationIdViewedPost(
        eventInvitationId: string,
    ): CancelablePromise<EventInvitationRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/invitations/{event_invitation_id}/viewed',
            path: {
                'event_invitation_id': eventInvitationId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Set All Event Invitations Viewed
     * @returns void
     * @throws ApiError
     */
    public static setAllEventInvitationsViewedEventsInvitationsViewedPost(): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/invitations/viewed',
        });
    }
    /**
     * Get Unviewed Event Invitations Count
     * @returns number Successful Response
     * @throws ApiError
     */
    public static getUnviewedEventInvitationsCountEventsInvitationsUnviewedGet(): CancelablePromise<number> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/invitations/unviewed',
        });
    }
}
