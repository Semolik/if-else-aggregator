/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_update_event_expert_image_experts__event_expert_id__image_put } from '../models/Body_update_event_expert_image_experts__event_expert_id__image_put';
import type { EventExpertRead } from '../models/EventExpertRead';
import type { EventExpertUpdate } from '../models/EventExpertUpdate';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class ExpertsService {
    /**
     * Update Event Expert
     * @param eventExpertId
     * @param requestBody
     * @returns EventExpertRead Successful Response
     * @throws ApiError
     */
    public static updateEventExpertExpertsEventExpertIdPut(
        eventExpertId: string,
        requestBody: EventExpertUpdate,
    ): CancelablePromise<EventExpertRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/experts/{event_expert_id}',
            path: {
                'event_expert_id': eventExpertId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Expert
     * @param eventExpertId
     * @returns EventExpertRead Successful Response
     * @throws ApiError
     */
    public static getEventExpertExpertsEventExpertIdGet(
        eventExpertId: string,
    ): CancelablePromise<EventExpertRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/experts/{event_expert_id}',
            path: {
                'event_expert_id': eventExpertId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Expert
     * @param eventExpertId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventExpertExpertsEventExpertIdDelete(
        eventExpertId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/experts/{event_expert_id}',
            path: {
                'event_expert_id': eventExpertId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event Expert Image
     * @param eventExpertId
     * @param formData
     * @returns EventExpertRead Successful Response
     * @throws ApiError
     */
    public static updateEventExpertImageExpertsEventExpertIdImagePut(
        eventExpertId: string,
        formData: Body_update_event_expert_image_experts__event_expert_id__image_put,
    ): CancelablePromise<EventExpertRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/experts/{event_expert_id}/image',
            path: {
                'event_expert_id': eventExpertId,
            },
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Expert Image
     * @param eventExpertId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventExpertImageExpertsEventExpertIdImageDelete(
        eventExpertId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/experts/{event_expert_id}/image',
            path: {
                'event_expert_id': eventExpertId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
