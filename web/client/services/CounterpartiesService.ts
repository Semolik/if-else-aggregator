/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_create_accreditation_request_counterparties_get } from '../models/Body_create_accreditation_request_counterparties_get';
import type { Body_create_accreditation_request_counterparties_requests_post } from '../models/Body_create_accreditation_request_counterparties_requests_post';
import type { CounterpartyRequestRead } from '../models/CounterpartyRequestRead';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class CounterpartiesService {
    /**
     * Create Accreditation Request
     * @param formData
     * @param counterpartyId
     * @returns any Successful Response
     * @throws ApiError
     */
    public static createAccreditationRequestCounterpartiesGet(
        formData: Body_create_accreditation_request_counterparties_get,
        counterpartyId?: string,
    ): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties',
            query: {
                'counterparty_id': counterpartyId,
            },
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty
     * @param id
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static getCounterpartyCounterpartiesIdGet(
        id: string,
    ): CancelablePromise<CounterpartyRequestRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{id}',
            path: {
                'id': id,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Accreditation Request
     * @param formData
     * @param counterpartyId
     * @returns any Successful Response
     * @throws ApiError
     */
    public static createAccreditationRequestCounterpartiesRequestsPost(
        formData: Body_create_accreditation_request_counterparties_requests_post,
        counterpartyId?: string,
    ): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/counterparties/requests',
            query: {
                'counterparty_id': counterpartyId,
            },
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Counterparty Request Status
     * @param id
     * @param accepted
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static updateCounterpartyRequestStatusCounterpartiesRequestsIdStatusPut(
        id: string,
        accepted?: (boolean | null),
    ): CancelablePromise<CounterpartyRequestRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/counterparties/requests/{id}/status',
            path: {
                'id': id,
            },
            query: {
                'accepted': accepted,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparties
     * @param page
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static getCounterpartiesCounterpartiesRequestsMyGet(
        page: number = 1,
    ): CancelablePromise<Array<CounterpartyRequestRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/requests/my',
            query: {
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparties
     * @param userId
     * @param page
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static getCounterpartiesCounterpartiesRequestsGet(
        userId?: (string | null),
        page: number = 1,
    ): CancelablePromise<Array<CounterpartyRequestRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/requests/',
            query: {
                'user_id': userId,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
