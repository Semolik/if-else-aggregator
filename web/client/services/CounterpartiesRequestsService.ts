/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_create_accreditation_request_counterparties_requests_post } from '../models/Body_create_accreditation_request_counterparties_requests_post';
import type { CounterpartyRequestRead } from '../models/CounterpartyRequestRead';
import type { CounterpartyUpdate } from '../models/CounterpartyUpdate';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class CounterpartiesRequestsService {
    /**
     * Get All Counterparties Requests
     * @param status
     * @param query
     * @param page
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static getAllCounterpartiesRequestsCounterpartiesRequestsGet(
        status: 'accepted' | 'rejected' | 'pending' | 'all',
        query: string,
        page: number = 1,
    ): CancelablePromise<Array<CounterpartyRequestRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/requests',
            query: {
                'page': page,
                'status': status,
                'query': query,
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
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static createAccreditationRequestCounterpartiesRequestsPost(
        formData: Body_create_accreditation_request_counterparties_requests_post,
        counterpartyId?: string,
    ): CancelablePromise<CounterpartyRequestRead> {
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
     * @param requestBody
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static updateCounterpartyRequestStatusCounterpartiesRequestsIdPut(
        id: string,
        requestBody: CounterpartyUpdate,
    ): CancelablePromise<CounterpartyRequestRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/counterparties/requests/{id}',
            path: {
                'id': id,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty Request
     * @param id
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static getCounterpartyRequestCounterpartiesRequestsIdGet(
        id: string,
    ): CancelablePromise<CounterpartyRequestRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/requests/{id}',
            path: {
                'id': id,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Has Accepted Counterparties
     * @returns boolean Successful Response
     * @throws ApiError
     */
    public static hasAcceptedCounterpartiesCounterpartiesRequestsHasAcceptedCounterpartiesGet(): CancelablePromise<boolean> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/requests/has_accepted_counterparties',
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
     * Get Counterparties Requests
     * @param page
     * @returns CounterpartyRequestRead Successful Response
     * @throws ApiError
     */
    public static getCounterpartiesRequestsCounterpartiesRequestsMyGet(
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
}
