/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { NotificationRead } from '../models/NotificationRead';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class NotificationsService {
    /**
     * Get Notifications
     * @returns NotificationRead Successful Response
     * @throws ApiError
     */
    public static getNotificationsNotificationsGet(): CancelablePromise<Array<NotificationRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/notifications/',
        });
    }
    /**
     * Get Unread Notifications Count
     * @returns number Successful Response
     * @throws ApiError
     */
    public static getUnreadNotificationsCountNotificationsUnreadCountGet(): CancelablePromise<number> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/notifications/unread-count',
        });
    }
    /**
     * Read All Notifications
     * @returns void
     * @throws ApiError
     */
    public static readAllNotificationsNotificationsReadAllPost(): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/notifications/read-all',
        });
    }
}
