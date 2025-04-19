/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CityRead } from '../models/CityRead';
import type { EventRead } from '../models/EventRead';
import type { GeoDecoderResult } from '../models/GeoDecoderResult';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class GeoService {
    /**
     * Get City
     * @param name
     * @returns CityRead Successful Response
     * @throws ApiError
     */
    public static getCityGeoCitiesCityToCoordinatesGet(
        name: string,
    ): CancelablePromise<CityRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/geo/cities/city-to-coordinates',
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
    public static getCitiesGeoCitiesGet(): CancelablePromise<Array<CityRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/geo/cities',
        });
    }
    /**
     * Get Events By City
     * Получить события по id города
     * @param cityId
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getEventsByCityGeoCitiesCityIdEventsGet(
        cityId: string,
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/geo/cities/{city_id}/events',
            path: {
                'city_id': cityId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get All Cities
     * Получить список городов
     * @param queryString
     * @returns CityRead Successful Response
     * @throws ApiError
     */
    public static getAllCitiesGeoCitiesAllGet(
        queryString?: (string | null),
    ): CancelablePromise<Array<CityRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/geo/cities/all',
            query: {
                'query_string': queryString,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Geocoder Request
     * @param name
     * @returns GeoDecoderResult Successful Response
     * @throws ApiError
     */
    public static geocoderRequestGeoGeocodeGet(
        name: string,
    ): CancelablePromise<Array<GeoDecoderResult>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/geo/geocode',
            query: {
                'name': name,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Coordinates To Address
     * @param latitude
     * @param longitude
     * @returns GeoDecoderResult Successful Response
     * @throws ApiError
     */
    public static coordinatesToAddressGeoGeocodeCoordinatesToAddressGet(
        latitude: number,
        longitude: number,
    ): CancelablePromise<GeoDecoderResult> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/geo/geocode/coordinates-to-address',
            query: {
                'latitude': latitude,
                'longitude': longitude,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
