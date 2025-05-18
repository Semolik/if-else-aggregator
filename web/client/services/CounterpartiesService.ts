/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_create_event_counterparties__counterparty_id__events_post } from '../models/Body_create_event_counterparties__counterparty_id__events_post';
import type { CityRead } from '../models/CityRead';
import type { Counterparty } from '../models/Counterparty';
import type { CounterpartyContactRead } from '../models/CounterpartyContactRead';
import type { CounterpartyContactsFields } from '../models/CounterpartyContactsFields';
import type { CounterpartyInfo } from '../models/CounterpartyInfo';
import type { CounterpartyRequestRead } from '../models/CounterpartyRequestRead';
import type { CounterpartyStats } from '../models/CounterpartyStats';
import type { CounterpartyStatsDay } from '../models/CounterpartyStatsDay';
import type { EventRead } from '../models/EventRead';
import type { EventReadFull } from '../models/EventReadFull';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class CounterpartiesService {
    /**
     * Get My Counterparties
     * @returns Counterparty Successful Response
     * @throws ApiError
     */
    public static getMyCounterpartiesCounterpartiesMyGet(): CancelablePromise<Array<Counterparty>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/my',
        });
    }
    /**
     * Get My Accepted Counterparties
     * @returns Counterparty Successful Response
     * @throws ApiError
     */
    public static getMyAcceptedCounterpartiesCounterpartiesMyAcceptedGet(): CancelablePromise<Array<Counterparty>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/my/accepted',
        });
    }
    /**
     * Get Favorite Counterparties
     * @param query
     * @param page
     * @returns CounterpartyInfo Successful Response
     * @throws ApiError
     */
    public static getFavoriteCounterpartiesCounterpartiesFavoritesGet(
        query?: string,
        page: number = 1,
    ): CancelablePromise<Array<CounterpartyInfo>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/favorites',
            query: {
                'query': query,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Favorite Counterparties Events
     * @param query
     * @param page
     * @param status
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getFavoriteCounterpartiesEventsCounterpartiesFavoritesEventsGet(
        query?: string,
        page: number = 1,
        status: 'all' | 'upcoming' | 'past' | 'now' = 'all',
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/favorites/events',
            query: {
                'query': query,
                'page': page,
                'status': status,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Set Favorite Status
     * @param counterpartyId
     * @param status
     * @returns boolean Successful Response
     * @throws ApiError
     */
    public static setFavoriteStatusCounterpartiesCounterpartyIdFavoriteStatusPut(
        counterpartyId: string,
        status: boolean,
    ): CancelablePromise<boolean> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/counterparties/{counterparty_id}/favorite-status',
            path: {
                'counterparty_id': counterpartyId,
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
     * Update Counterparty Contacts
     * @param counterpartyId
     * @param requestBody
     * @returns CounterpartyContactRead Successful Response
     * @throws ApiError
     */
    public static updateCounterpartyContactsCounterpartiesCounterpartyIdContactsPut(
        counterpartyId: string,
        requestBody: CounterpartyContactsFields,
    ): CancelablePromise<CounterpartyContactRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/counterparties/{counterparty_id}/contacts',
            path: {
                'counterparty_id': counterpartyId,
            },
            body: requestBody,
            mediaType: 'application/json',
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
    public static getCounterpartiesCounterpartiesCounterpartyIdRequestsGet(
        page: number = 1,
    ): CancelablePromise<Array<CounterpartyRequestRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{counterparty_id}/requests',
            query: {
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty Subscriptions
     * @param query
     * @param page
     * @returns Counterparty Successful Response
     * @throws ApiError
     */
    public static getCounterpartySubscriptionsCounterpartiesSubscriptionsGet(
        query?: string,
        page: number = 1,
    ): CancelablePromise<Array<Counterparty>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/subscriptions',
            query: {
                'query': query,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty
     * @param id
     * @returns CounterpartyInfo Successful Response
     * @throws ApiError
     */
    public static getCounterpartyCounterpartiesIdGet(
        id: string,
    ): CancelablePromise<CounterpartyInfo> {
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
     * Create Counterparty View
     * @param id
     * @returns any Successful Response
     * @throws ApiError
     */
    public static createCounterpartyViewCounterpartiesIdViewsPost(
        id: string,
    ): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/counterparties/{id}/views',
            path: {
                'id': id,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty Full Info
     * @param id
     * @returns Counterparty Successful Response
     * @throws ApiError
     */
    public static getCounterpartyFullInfoCounterpartiesIdFullInfoGet(
        id: string,
    ): CancelablePromise<Counterparty> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{id}/full-info',
            path: {
                'id': id,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Event
     * @param counterpartyId
     * @param formData
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static createEventCounterpartiesCounterpartyIdEventsPost(
        counterpartyId: string,
        formData: Body_create_event_counterparties__counterparty_id__events_post,
    ): CancelablePromise<EventRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/counterparties/{counterparty_id}/events',
            path: {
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
     * Get Events
     * @param counterpartyId
     * @param page
     * @param query
     * @param status
     * @returns any Successful Response
     * @throws ApiError
     */
    public static getEventsCounterpartiesCounterpartyIdEventsGet(
        counterpartyId: string,
        page: number = 1,
        query?: string,
        status: 'all' | 'upcoming' | 'past' | 'now' = 'all',
    ): CancelablePromise<Array<(EventRead | EventReadFull)>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{counterparty_id}/events',
            path: {
                'counterparty_id': counterpartyId,
            },
            query: {
                'page': page,
                'query': query,
                'status': status,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Most Popular City
     * @param counterpartyId
     * @returns CityRead Successful Response
     * @throws ApiError
     */
    public static getMostPopularCityCounterpartiesCounterpartyIdMostPopularCityGet(
        counterpartyId: string,
    ): CancelablePromise<CityRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{counterparty_id}/most-popular-city',
            path: {
                'counterparty_id': counterpartyId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Counterparty
     * @param counterpartyId
     * @returns void
     * @throws ApiError
     */
    public static deleteCounterpartyCounterpartiesCounterpartyIdDelete(
        counterpartyId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/counterparties/{counterparty_id}',
            path: {
                'counterparty_id': counterpartyId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Counterparty Subscription Status
     * @param counterpartyId
     * @param status
     * @returns boolean Successful Response
     * @throws ApiError
     */
    public static updateCounterpartySubscriptionStatusCounterpartiesCounterpartyIdSubscribePut(
        counterpartyId: string,
        status: boolean,
    ): CancelablePromise<boolean> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/counterparties/{counterparty_id}/subscribe',
            path: {
                'counterparty_id': counterpartyId,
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
     * Get Counterparty Stats
     * @param id
     * @returns CounterpartyStats Successful Response
     * @throws ApiError
     */
    public static getCounterpartyStatsCounterpartiesIdStatsGet(
        id: string,
    ): CancelablePromise<CounterpartyStats> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{id}/stats',
            path: {
                'id': id,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty Min Date
     * @param id
     * @returns string Successful Response
     * @throws ApiError
     */
    public static getCounterpartyMinDateCounterpartiesIdStatsPeriodMinDateGet(
        id: string,
    ): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{id}/stats/period/min-date',
            path: {
                'id': id,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Counterparty Stats Period
     * @param id
     * @param startDate
     * @param endDate
     * @returns CounterpartyStatsDay Successful Response
     * @throws ApiError
     */
    public static getCounterpartyStatsPeriodCounterpartiesIdStatsPeriodGet(
        id: string,
        startDate: string,
        endDate: string,
    ): CancelablePromise<Array<CounterpartyStatsDay>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/counterparties/{id}/stats/period',
            path: {
                'id': id,
            },
            query: {
                'start_date': startDate,
                'end_date': endDate,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
