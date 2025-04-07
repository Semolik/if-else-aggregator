/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CityRead } from '../models/CityRead';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class CitiesService {
    /**
     * Get City
     * @param name
     * @returns CityRead Successful Response
     * @throws ApiError
     */
    public static getCityCitiesCityToCoordinatesGet(
        name: string,
    ): CancelablePromise<CityRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/cities/city-to-coordinates',
            query: {
                'name': name,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Cities
     * Получить список городов
     * @returns CityRead Successful Response
     * @throws ApiError
     */
    public static getCitiesCitiesGet(): CancelablePromise<Array<CityRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/cities',
        });
    }
}
