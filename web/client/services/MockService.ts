/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { UserRead } from '../models/UserRead';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class MockService {
    /**
     * Create Users
     * Create mock users.
     * @param count
     * @returns UserRead Successful Response
     * @throws ApiError
     */
    public static createUsersMockDataUsersPost(
        count: number = 1,
    ): CancelablePromise<UserRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/mock-data/users',
            query: {
                'count': count,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
