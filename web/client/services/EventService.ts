/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_create_event_expert_events__event_id__experts_post } from '../models/Body_create_event_expert_events__event_id__experts_post';
import type { Body_update_event_image_events__event_id__image_post } from '../models/Body_update_event_image_events__event_id__image_post';
import type { CreateEventReview } from '../models/CreateEventReview';
import type { EventExpertRead } from '../models/EventExpertRead';
import type { EventRead } from '../models/EventRead';
import type { EventReadFull } from '../models/EventReadFull';
import type { EventReadWeight } from '../models/EventReadWeight';
import type { EventSessionCreate } from '../models/EventSessionCreate';
import type { EventSessionRead } from '../models/EventSessionRead';
import type { EventSessionReadFriends } from '../models/EventSessionReadFriends';
import type { EventSessionWithStatus } from '../models/EventSessionWithStatus';
import type { EventStats } from '../models/EventStats';
import type { EventStatsDay } from '../models/EventStatsDay';
import type { EventUpdate } from '../models/EventUpdate';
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
     * Get Popular Events
     * @param cityId
     * @param page
     * @returns EventReadWeight Successful Response
     * @throws ApiError
     */
    public static getPopularEventsEventsRecommendedGet(
        cityId?: string,
        page: number = 1,
    ): CancelablePromise<Array<EventReadWeight>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/recommended',
            query: {
                'city_id': cityId,
                'page': page,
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
     * Get Event Sessions Count
     * @param eventId
     * @returns number Successful Response
     * @throws ApiError
     */
    public static getEventSessionsCountEventsEventIdSessionsCountGet(
        eventId: string,
    ): CancelablePromise<number> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/sessions/count',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Sessions Out Of Range Count
     * @param eventId
     * @param periodStart
     * @param periodEnd
     * @returns number Successful Response
     * @throws ApiError
     */
    public static getEventSessionsOutOfRangeCountEventsEventIdSessionsOutOfRangeGet(
        eventId: string,
        periodStart: string,
        periodEnd: string,
    ): CancelablePromise<number> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/sessions/out-of-range',
            path: {
                'event_id': eventId,
            },
            query: {
                'period_start': periodStart,
                'period_end': periodEnd,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Sessions
     * @param eventId
     * @param filterPast Фильтровать прошедшие сессии
     * @returns EventSessionWithStatus Successful Response
     * @throws ApiError
     */
    public static getEventSessionsEventsEventIdSessionsGet(
        eventId: string,
        filterPast: boolean = false,
    ): CancelablePromise<Array<EventSessionWithStatus>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/sessions',
            path: {
                'event_id': eventId,
            },
            query: {
                'filter_past': filterPast,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Event Session
     * @param eventId
     * @param requestBody
     * @returns EventSessionRead Successful Response
     * @throws ApiError
     */
    public static createEventSessionEventsEventIdSessionsPost(
        eventId: string,
        requestBody: EventSessionCreate,
    ): CancelablePromise<EventSessionRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/{event_id}/sessions',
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
     * Get Interested Users
     * @param eventId
     * @param queryString
     * @param page
     * @returns UserReadShort Successful Response
     * @throws ApiError
     */
    public static getInterestedUsersEventsEventIdInterestedUsersPublicGet(
        eventId: string,
        queryString?: string,
        page: number = 1,
    ): CancelablePromise<Array<UserReadShort>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/interested/users-public',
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
    /**
     * Get My Event Review
     * @param eventId
     * @returns any Successful Response
     * @throws ApiError
     */
    public static getMyEventReviewEventsEventIdReviewsMyGet(
        eventId: string,
    ): CancelablePromise<(ReadEventReviewShort | null)> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/reviews/my',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Registrations Friends Count
     * @param eventId
     * @returns number Successful Response
     * @throws ApiError
     */
    public static getEventRegistrationsFriendsCountEventsEventIdRegistrationsFriendsCountGet(
        eventId: string,
    ): CancelablePromise<number> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/registrations/friends/count',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Registrations Friends
     * @param eventId
     * @returns EventSessionReadFriends Successful Response
     * @throws ApiError
     */
    public static getEventRegistrationsFriendsEventsEventIdSessionsFriendsGet(
        eventId: string,
    ): CancelablePromise<Array<EventSessionReadFriends>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/sessions/friends',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Event View
     * @param eventId
     * @returns any Successful Response
     * @throws ApiError
     */
    public static createEventViewEventsEventIdViewsPost(
        eventId: string,
    ): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/{event_id}/views',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Stats By Period
     * @param eventId
     * @param periodStart
     * @param periodEnd
     * @returns EventStatsDay Successful Response
     * @throws ApiError
     */
    public static getEventStatsByPeriodEventsEventIdStatsPeriodGet(
        eventId: string,
        periodStart: string,
        periodEnd: string,
    ): CancelablePromise<Array<EventStatsDay>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/stats/period',
            path: {
                'event_id': eventId,
            },
            query: {
                'period_start': periodStart,
                'period_end': periodEnd,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Stats Min Date
     * @param eventId
     * @returns string Successful Response
     * @throws ApiError
     */
    public static getEventStatsMinDateEventsEventIdStatsPeriodMinDateGet(
        eventId: string,
    ): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/stats/period/min-date',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Total Stats
     * @param eventId
     * @returns EventStats Successful Response
     * @throws ApiError
     */
    public static getEventTotalStatsEventsEventIdStatsGet(
        eventId: string,
    ): CancelablePromise<EventStats> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/stats',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Can Edit Event
     * @param eventId
     * @returns boolean Successful Response
     * @throws ApiError
     */
    public static canEditEventEventsEventIdCanEditGet(
        eventId: string,
    ): CancelablePromise<boolean> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/can-edit',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Similar Events
     * @param eventId
     * @param cityId
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getSimilarEventsEventsEventIdSimilarGet(
        eventId: string,
        cityId?: string,
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/similar',
            path: {
                'event_id': eventId,
            },
            query: {
                'city_id': cityId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Event Experts
     * @param eventId
     * @returns EventExpertRead Successful Response
     * @throws ApiError
     */
    public static getEventExpertsEventsEventIdExpertsGet(
        eventId: string,
    ): CancelablePromise<Array<EventExpertRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/events/{event_id}/experts',
            path: {
                'event_id': eventId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Create Event Expert
     * @param eventId
     * @param formData
     * @returns EventExpertRead Successful Response
     * @throws ApiError
     */
    public static createEventExpertEventsEventIdExpertsPost(
        eventId: string,
        formData: Body_create_event_expert_events__event_id__experts_post,
    ): CancelablePromise<EventExpertRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/events/{event_id}/experts',
            path: {
                'event_id': eventId,
            },
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
