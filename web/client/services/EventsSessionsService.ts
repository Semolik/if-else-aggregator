/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventSessionRead } from '../models/EventSessionRead';
import type { EventSessionUpdate } from '../models/EventSessionUpdate';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventsSessionsService {
    /**
     * Get Event Session
     * @param sessionId
     * @returns EventSessionRead Successful Response
     * @throws ApiError
     */
    public static getEventSessionEventsSessionsSessionIdGet(
        sessionId: string,
    ): CancelablePromise<EventSessionRead> {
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
}
