/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventRegistrationStatus } from '../models/EventRegistrationStatus';
import type { EventSessionRegistration } from '../models/EventSessionRegistration';
import type { EventSessionRegistrationFull } from '../models/EventSessionRegistrationFull';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventsSessionsRegistrationsService {
    /**
     * Get Me Events Sessions Registrations
     * @param queryString
     * @param status
     * @param page
     * @returns EventSessionRegistrationFull Successful Response
     * @throws ApiError
     */
    public static getMeEventsSessionsRegistrationsEventsSessionsRegistrationsMeGet(
        queryString?: string,
        status: 'all' | 'upcoming' | 'past' | 'now' = 'all',
        page: number = 1,
    ): CancelablePromise<Array<EventSessionRegistrationFull>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/sessions/registrations/me',
            query: {
                'query_string': queryString,
                'status': status,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event Session Registration
     * @param registrationId
     * @param status
     * @returns EventSessionRegistration Successful Response
     * @throws ApiError
     */
    public static updateEventSessionRegistrationEventsSessionsRegistrationsRegistrationIdPut(
        registrationId: string,
        status: EventRegistrationStatus,
    ): CancelablePromise<EventSessionRegistration> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/events/sessions/registrations/{registration_id}',
            path: {
                'registration_id': registrationId,
            },
            query: {
                'status': status,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Session Registration
     * @param registrationId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventSessionRegistrationEventsSessionsRegistrationsRegistrationIdDelete(
        registrationId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/sessions/registrations/{registration_id}',
            path: {
                'registration_id': registrationId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
