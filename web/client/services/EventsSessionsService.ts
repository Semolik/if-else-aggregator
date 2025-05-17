/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventInvitationRead } from '../models/EventInvitationRead';
import type { EventSessionRead } from '../models/EventSessionRead';
import type { EventSessionRegistration } from '../models/EventSessionRegistration';
import type { EventSessionRegistrationFull } from '../models/EventSessionRegistrationFull';
import type { EventSessionStats } from '../models/EventSessionStats';
import type { EventSessionUpdate } from '../models/EventSessionUpdate';
import type { EventSessionWithStatus } from '../models/EventSessionWithStatus';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventsSessionsService {
    /**
     * Get Event Session
     * @param sessionId
     * @returns EventSessionWithStatus Successful Response
     * @throws ApiError
     */
    public static getEventSessionEventsSessionsSessionIdGet(
        sessionId: string,
    ): CancelablePromise<EventSessionWithStatus> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/sessions/{session_id}',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event Session
     * @param sessionId
     * @param requestBody
     * @returns EventSessionRead Successful Response
     * @throws ApiError
     */
    public static updateEventSessionEventsSessionsSessionIdPut(
        sessionId: string,
        requestBody: EventSessionUpdate,
    ): CancelablePromise<EventSessionRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/events/sessions/{session_id}',
            path: {
                'session_id': sessionId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Session
     * @param sessionId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventSessionEventsSessionsSessionIdDelete(
        sessionId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/sessions/{session_id}',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Session Registration Stats
     * @param sessionId
     * @returns EventSessionStats Successful Response
     * @throws ApiError
     */
    public static getEventSessionRegistrationStatsEventsSessionsSessionIdStatsGet(
        sessionId: string,
    ): CancelablePromise<EventSessionStats> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/sessions/{session_id}/stats',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Event Invitation
     * @param sessionId
     * @param toUserId
     * @returns EventInvitationRead Successful Response
     * @throws ApiError
     */
    public static createEventInvitationEventsSessionsSessionIdInvitationsPost(
        sessionId: string,
        toUserId: string,
    ): CancelablePromise<EventInvitationRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/sessions/{session_id}/invitations',
            path: {
                'session_id': sessionId,
            },
            query: {
                'to_user_id': toUserId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Register To Event Session
     * @param sessionId
     * @returns EventSessionRegistration Successful Response
     * @throws ApiError
     */
    public static registerToEventSessionEventsSessionsSessionIdRegistrationsPost(
        sessionId: string,
    ): CancelablePromise<EventSessionRegistration> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/sessions/{session_id}/registrations',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Unregister From Event Session
     * @param sessionId
     * @returns void
     * @throws ApiError
     */
    public static unregisterFromEventSessionEventsSessionsSessionIdRegistrationsDelete(
        sessionId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/sessions/{session_id}/registrations',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Session Registrations
     * @param sessionId
     * @param queryString
     * @param page
     * @param status
     * @returns EventSessionRegistration Successful Response
     * @throws ApiError
     */
    public static getEventSessionRegistrationsEventsSessionsSessionIdRegistrationsGet(
        sessionId: string,
        queryString?: string,
        page: number = 1,
        status: 'all' | 'pending' | 'accepted' | 'rejected' = 'all',
    ): CancelablePromise<Array<EventSessionRegistration>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/sessions/{session_id}/registrations',
            path: {
                'session_id': sessionId,
            },
            query: {
                'query_string': queryString,
                'page': page,
                'status': status,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get My Event Session Registration
     * @param sessionId
     * @returns any Successful Response
     * @throws ApiError
     */
    public static getMyEventSessionRegistrationEventsSessionsSessionIdRegistrationsMeGet(
        sessionId: string,
    ): CancelablePromise<(EventSessionRegistrationFull | null)> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/sessions/{session_id}/registrations/me',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Reject Pending Event Session Registration
     * @param sessionId
     * @returns void
     * @throws ApiError
     */
    public static rejectPendingEventSessionRegistrationEventsSessionsSessionIdRegistrationsRejectPendingPost(
        sessionId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/sessions/{session_id}/registrations/reject-pending',
            path: {
                'session_id': sessionId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
