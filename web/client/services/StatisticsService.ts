/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CityStats } from '../models/CityStats';
import type { CounterpartyStatsDay } from '../models/CounterpartyStatsDay';
import type { RegistrationsDay } from '../models/RegistrationsDay';
import type { Statistics } from '../models/Statistics';
import type { UsersStatsDay } from '../models/UsersStatsDay';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class StatisticsService {
    /**
     * Get Users Statistics
     * @returns Statistics Successful Response
     * @throws ApiError
     */
    public static getUsersStatisticsStatisticsGet(): CancelablePromise<Statistics> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics',
        });
    }
    /**
     * Get Counterparty Statistics
     * @param startDate
     * @param endDate
     * @returns CounterpartyStatsDay Successful Response
     * @throws ApiError
     */
    public static getCounterpartyStatisticsStatisticsPeriodGet(
        startDate: string,
        endDate: string,
    ): CancelablePromise<Array<CounterpartyStatsDay>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/period',
            query: {
                'start_date': startDate,
                'end_date': endDate,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Min Date
     * @returns string Successful Response
     * @throws ApiError
     */
    public static getMinDateStatisticsPeriodMinDateGet(): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/period/min-date',
        });
    }
    /**
     * Get Registrations Statistics
     * @param startDate
     * @param endDate
     * @returns RegistrationsDay Successful Response
     * @throws ApiError
     */
    public static getRegistrationsStatisticsStatisticsRegistrationsPeriodGet(
        startDate: string,
        endDate: string,
    ): CancelablePromise<Array<RegistrationsDay>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/registrations/period',
            query: {
                'start_date': startDate,
                'end_date': endDate,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Registrations Min Date
     * @returns string Successful Response
     * @throws ApiError
     */
    public static getRegistrationsMinDateStatisticsRegistrationsPeriodMinDateGet(): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/registrations/period/min-date',
        });
    }
    /**
     * Get Users Statistics
     * @param startDate
     * @param endDate
     * @returns UsersStatsDay Successful Response
     * @throws ApiError
     */
    public static getUsersStatisticsStatisticsAuthPeriodGet(
        startDate: string,
        endDate: string,
    ): CancelablePromise<Array<UsersStatsDay>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/auth/period',
            query: {
                'start_date': startDate,
                'end_date': endDate,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Auth Min Date
     * @returns string Successful Response
     * @throws ApiError
     */
    public static getAuthMinDateStatisticsAuthPeriodMinDateGet(): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/auth/period/min-date',
        });
    }
    /**
     * Get Cities Statistics
     * @returns CityStats Successful Response
     * @throws ApiError
     */
    public static getCitiesStatisticsStatisticsCitiesGet(): CancelablePromise<Array<CityStats>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/statistics/cities',
        });
    }
}
