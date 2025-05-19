/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class MockDataService {
    /**
     * Generate Event Reviews
     * @param eventId
     * @param count
     * @returns any Successful Response
     * @throws ApiError
     */
    public static generateEventReviewsMockDataEventIdReviewsGeneratePost(
        eventId: string,
        count: number,
    ): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/mock-data/{event_id}/reviews/generate',
            path: {
                'event_id': eventId,
            },
            query: {
                'count': count,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Generate Blocks
     * @returns any Successful Response
     * @throws ApiError
     */
    public static generateBlocksMockDataGenerateBlocksPost(): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/mock-data/generate/blocks',
        });
    }
    /**
     * Generate Mock Data New
     * @returns any Successful Response
     * @throws ApiError
     */
    public static generateMockDataNewMockDataGenerateNewPost(): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/mock-data/generate/new',
        });
    }
}
