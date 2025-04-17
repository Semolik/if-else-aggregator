/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventRead } from '../models/EventRead';
import type { TagCreate } from '../models/TagCreate';
import type { TagRead } from '../models/TagRead';
import type { TagUpdate } from '../models/TagUpdate';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class TagsService {
    /**
     * Create Tag
     * @param requestBody
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static createTagTagsPost(
        requestBody: TagCreate,
    ): CancelablePromise<TagRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/tags',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Tags
     * @param query
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static getTagsTagsGet(
        query?: string,
    ): CancelablePromise<Array<TagRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/tags',
            query: {
                'query': query,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Set Favorite Status
     * @param tagId
     * @param status
     * @returns boolean Successful Response
     * @throws ApiError
     */
    public static setFavoriteStatusTagsTagIdFavoriteStatusPut(
        tagId: string,
        status: boolean,
    ): CancelablePromise<boolean> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/tags/{tag_id}/favorite-status',
            path: {
                'tag_id': tagId,
            },
            query: {
                'status': status,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Popular Tags
     * @param query
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static getPopularTagsTagsPopularGet(
        query?: string,
    ): CancelablePromise<Array<TagRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/tags/popular',
            query: {
                'query': query,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Favorite Popular Tags
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static getFavoritePopularTagsTagsFavoritesPopularGet(): CancelablePromise<Array<TagRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/tags/favorites/popular',
        });
    }
    /**
     * Get Favorite Tags
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static getFavoriteTagsTagsFavoritesGet(): CancelablePromise<Array<TagRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/tags/favorites',
        });
    }
    /**
     * Update Tag
     * @param tagId
     * @param requestBody
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static updateTagTagsTagIdPut(
        tagId: string,
        requestBody: TagUpdate,
    ): CancelablePromise<TagRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/tags/{tag_id}',
            path: {
                'tag_id': tagId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Tag
     * @param tagId
     * @returns void
     * @throws ApiError
     */
    public static deleteTagTagsTagIdDelete(
        tagId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/tags/{tag_id}',
            path: {
                'tag_id': tagId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Tag By Id
     * @param tagId
     * @returns TagRead Successful Response
     * @throws ApiError
     */
    public static getTagByIdTagsTagIdGet(
        tagId: string,
    ): CancelablePromise<TagRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/tags/{tag_id}',
            path: {
                'tag_id': tagId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Events By Tag
     * @param tagId
     * @param page
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getEventsByTagTagsTagIdEventsGet(
        tagId: string,
        page: number = 1,
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/tags/{tag_id}/events',
            path: {
                'tag_id': tagId,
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
