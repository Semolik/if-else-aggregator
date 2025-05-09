/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_update_event_image_events__event_id__image_post } from '../models/Body_update_event_image_events__event_id__image_post';
import type { CreateEventReview } from '../models/CreateEventReview';
import type { EventRead } from '../models/EventRead';
import type { EventReadFull } from '../models/EventReadFull';
import type { EventUpdate } from '../models/EventUpdate';
import type { EventUser } from '../models/EventUser';
import type { ImageInfo } from '../models/ImageInfo';
import type { InterestedStatus } from '../models/InterestedStatus';
import type { ReadEventReviewShort } from '../models/ReadEventReviewShort';
import type { UserReadShort } from '../models/UserReadShort';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class EventService {
    /**
     * Get Events In Area
     * @param lowerLeftLatitude
     * @param lowerLeftLongitude
     * @param upperRightLatitude
     * @param upperRightLongitude
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getEventsInAreaEventsGet(
        lowerLeftLatitude: number,
        lowerLeftLongitude: number,
        upperRightLatitude: number,
        upperRightLongitude: number,
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events',
            query: {
                'lower_left_latitude': lowerLeftLatitude,
                'lower_left_longitude': lowerLeftLongitude,
                'upper_right_latitude': upperRightLatitude,
                'upper_right_longitude': upperRightLongitude,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Popular Events By City
     * Получить популярные события по id города
     * @param cityId
     * @param queryString
     * @param page
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getPopularEventsByCityEventsPopularGet(
        cityId?: string,
        queryString?: string,
        page: number = 1,
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/popular',
            query: {
                'city_id': cityId,
                'query_string': queryString,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Interested Events
     * @param queryString
     * @param page
     * @param status
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getInterestedEventsEventsInterestedGet(
        queryString?: string,
        page: number = 1,
        status: 'all' | 'upcoming' | 'past' | 'now' = 'all',
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/interested',
            query: {
                'query_string': queryString,
                'page': page,
                'status': status,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event
     * @param eventId
     * @param requestBody
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static updateEventEventsEventIdPut(
        eventId: string,
        requestBody: EventUpdate,
    ): CancelablePromise<EventRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/events/{event_id}',
            path: {
                'event_id': eventId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event
     * @param eventId
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getEventEventsEventIdGet(
        eventId: string,
    ): CancelablePromise<EventRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event
     * @param eventId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventEventsEventIdDelete(
        eventId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/{event_id}',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Full
     * @param eventId
     * @returns EventReadFull Successful Response
     * @throws ApiError
     */
    public static getEventFullEventsEventIdFullGet(
        eventId: string,
    ): CancelablePromise<EventReadFull> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/full',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Users
     * @param eventId
     * @param page
     * @returns EventUser Successful Response
     * @throws ApiError
     */
    public static getEventUsersEventsEventIdUsersGet(
        eventId: string,
        page: number = 1,
    ): CancelablePromise<Array<EventUser>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/users',
            path: {
                'event_id': eventId,
            },
            query: {
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Register To Event
     * @param eventId
     * @returns void
     * @throws ApiError
     */
    public static registerToEventEventsEventIdUsersPost(
        eventId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/{event_id}/users',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Even Public Users
     * @param eventId
     * @param queryString
     * @param page
     * @returns UserReadShort Successful Response
     * @throws ApiError
     */
    public static getEvenPublicUsersEventsEventIdUsersAcceptedPublicGet(
        eventId: string,
        queryString?: string,
        page: number = 1,
    ): CancelablePromise<Array<UserReadShort>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/users/accepted/public',
            path: {
                'event_id': eventId,
            },
            query: {
                'query_string': queryString,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Friends
     * @param eventId
     * @returns EventUser Successful Response
     * @throws ApiError
     */
    public static getEventFriendsEventsEventIdUsersAcceptedFriendsGet(
        eventId: string,
    ): CancelablePromise<Array<EventUser>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/users/accepted/friends',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Event Image
     * @param eventId
     * @param formData
     * @param isDetail Детальное изображение
     * @returns ImageInfo Successful Response
     * @throws ApiError
     */
    public static updateEventImageEventsEventIdImagePost(
        eventId: string,
        formData: Body_update_event_image_events__event_id__image_post,
        isDetail: boolean = false,
    ): CancelablePromise<ImageInfo> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/{event_id}/image',
            path: {
                'event_id': eventId,
            },
            query: {
                'is_detail': isDetail,
            },
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Event Detail Image
     * @param eventId
     * @returns void
     * @throws ApiError
     */
    public static deleteEventDetailImageEventsEventIdDetailImageDelete(
        eventId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/events/{event_id}/detail-image',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Set Interested Status
     * Установить статус интереса к мероприятию и/или отметить как посещенное.
     *
     * - Если interested=True: добавить в список желаемых
     * - Если interested=False: удалить из списка желаемых
     * @param eventId
     * @param interested Интерес к мероприятию
     * @returns InterestedStatus Successful Response
     * @throws ApiError
     */
    public static setInterestedStatusEventsEventIdInterestedPut(
        eventId: string,
        interested: boolean,
    ): CancelablePromise<InterestedStatus> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/events/{event_id}/interested',
            path: {
                'event_id': eventId,
            },
            query: {
                'interested': interested,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Event Review
     * @param eventId
     * @param requestBody
     * @returns ReadEventReviewShort Successful Response
     * @throws ApiError
     */
    public static createEventReviewEventsEventIdReviewsPost(
        eventId: string,
        requestBody: CreateEventReview,
    ): CancelablePromise<ReadEventReviewShort> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/{event_id}/reviews',
            path: {
                'event_id': eventId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Reviews
     * @param eventId
     * @param page
     * @returns ReadEventReviewShort Successful Response
     * @throws ApiError
     */
    public static getEventReviewsEventsEventIdReviewsGet(
        eventId: string,
        page: number = 1,
    ): CancelablePromise<Array<ReadEventReviewShort>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/reviews',
            path: {
                'event_id': eventId,
            },
            query: {
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
