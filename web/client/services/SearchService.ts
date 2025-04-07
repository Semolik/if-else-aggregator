/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { SearchEntity } from '../models/SearchEntity';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class SearchService {
    /**
     * Search Entities
     * @param query
     * @param online
     * @param tagsIds
     * @param dateFrom
     * @param dateTo
     * @param cityId
     * @returns SearchEntity Successful Response
     * @throws ApiError
     */
    public static searchEntitiesSearchGet(
        query: string,
        online?: (boolean | null),
        tagsIds?: (Array<string> | null),
        dateFrom?: (string | null),
        dateTo?: (string | null),
        cityId?: (string | null),
    ): CancelablePromise<Array<SearchEntity>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/search',
            query: {
                'query': query,
                'online': online,
                'tags_ids': tagsIds,
                'date_from': dateFrom,
                'date_to': dateTo,
                'city_id': cityId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
