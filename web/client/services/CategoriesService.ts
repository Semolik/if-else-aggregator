/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CategoryCreate } from '../models/CategoryCreate';
import type { CategoryNested } from '../models/CategoryNested';
import type { CategoryRead } from '../models/CategoryRead';
import type { CategoryUpdate } from '../models/CategoryUpdate';
import type { EventRead } from '../models/EventRead';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class CategoriesService {
    /**
     * Create Category
     * @param requestBody
     * @returns CategoryRead Successful Response
     * @throws ApiError
     */
    public static createCategoryCategoriesPost(
        requestBody: CategoryCreate,
    ): CancelablePromise<CategoryRead> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/categories',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Categories
     * Получить список категорий
     * Если parent_id не указан - возвращаются корневые категории
     * @param parentId
     * @param query
     * @returns CategoryRead Successful Response
     * @throws ApiError
     */
    public static getCategoriesCategoriesGet(
        parentId?: (string | null),
        query?: (string | null),
    ): CancelablePromise<Array<CategoryRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/categories',
            query: {
                'parent_id': parentId,
                'query': query,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Available Categories
     * Получить доступные категории для создания мероприятия
     * @param query
     * @returns CategoryRead Successful Response
     * @throws ApiError
     */
    public static getAvailableCategoriesCategoriesAvailableForEventsGet(
        query?: (string | null),
    ): CancelablePromise<Array<CategoryRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/categories/available-for-events',
            query: {
                'query': query,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Category
     * @param categoryId
     * @returns CategoryNested Successful Response
     * @throws ApiError
     */
    public static getCategoryCategoriesCategoryIdGet(
        categoryId: string,
    ): CancelablePromise<CategoryNested> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/categories/{category_id}',
            path: {
                'category_id': categoryId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update Category
     * Обновить категорию (только для модераторов)
     * @param categoryId
     * @param requestBody
     * @returns CategoryRead Successful Response
     * @throws ApiError
     */
    public static updateCategoryCategoriesCategoryIdPut(
        categoryId: string,
        requestBody: CategoryUpdate,
    ): CancelablePromise<CategoryRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/categories/{category_id}',
            path: {
                'category_id': categoryId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete Category
     * Удалить категорию (только для модераторов)
     * @param categoryId
     * @returns any Successful Response
     * @throws ApiError
     */
    public static deleteCategoryCategoriesCategoryIdDelete(
        categoryId: string,
    ): CancelablePromise<any> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/categories/{category_id}',
            path: {
                'category_id': categoryId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Category Events
     * Получить мероприятия в категории
     * @param categoryId
     * @param page
     * @param sort
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getCategoryEventsCategoriesCategoryIdEventsGet(
        categoryId: string,
        page: number = 1,
        sort: 'date' | 'popularity' = 'date',
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/categories/{category_id}/events',
            path: {
                'category_id': categoryId,
            },
            query: {
                'page': page,
                'sort': sort,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
}
