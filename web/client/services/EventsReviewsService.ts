/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CreateEventReview } from '../models/CreateEventReview';
import type { ReadEventReview } from '../models/ReadEventReview';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventsReviewsService {
    /**
     * Get Event Review
     * @param reviewId
     * @returns ReadEventReview Successful Response
     * @throws ApiError
     */
    public static getEventReviewEventsReviewsReviewIdGet(
        reviewId: string,
    ): CancelablePromise<ReadEventReview> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/reviews/{review_id}',
            path: {
                'review_id': reviewId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event Review
     * @param reviewId
     * @param requestBody
     * @returns ReadEventReview Successful Response
     * @throws ApiError
     */
    public static updateEventReviewEventsReviewsReviewIdPut(
        reviewId: string,
        requestBody: CreateEventReview,
    ): CancelablePromise<ReadEventReview> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/events/reviews/{review_id}',
            path: {
                'review_id': reviewId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Review
     * @param reviewId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventReviewEventsReviewsReviewIdDelete(
        reviewId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/reviews/{review_id}',
            path: {
                'review_id': reviewId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
