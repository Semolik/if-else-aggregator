/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class MockDataService {
    /**
     * Generate Mock Data
     * @returns any Successful Response
     * @throws ApiError
     */
    public static generateMockDataMockDataGeneratePost(): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/mock-data/generate',
        });
    }
}
