/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Body_update_user_image_users__user_id__avatar_put } from '../models/Body_update_user_image_users__user_id__avatar_put';
import type { Body_update_user_image_users_me_avatar_put } from '../models/Body_update_user_image_users_me_avatar_put';
import type { EventRead } from '../models/EventRead';
import type { FriendStatusResponse } from '../models/FriendStatusResponse';
import type { FriendUser } from '../models/FriendUser';
import type { FriendUserModerator } from '../models/FriendUserModerator';
import type { UserRead } from '../models/UserRead';
import type { UserReadShort } from '../models/UserReadShort';
import type { UserReadShortRegistration } from '../models/UserReadShortRegistration';
import type { UserUpdate } from '../models/UserUpdate';
import type { CancelablePromise } from '../core/CancelablePromise';
import { OpenAPI } from '../core/OpenAPI';
import { request as __request } from '../core/request';
export class UsersService {
    /**
     * Users:Current User
     * @returns UserRead Successful Response
     * @throws ApiError
     */
    public static usersCurrentUserUsersMeGet(): CancelablePromise<UserRead> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/me',
        });
    }
    /**
     * Update User Me
     * @param requestBody
     * @returns UserRead Successful Response
     * @throws ApiError
     */
    public static updateUserMeUsersMePut(
        requestBody: UserUpdate,
    ): CancelablePromise<UserRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/users/me',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update User
     * @param userId
     * @param requestBody
     * @returns UserRead Successful Response
     * @throws ApiError
     */
    public static updateUserUsersUserIdPut(
        userId: string,
        requestBody: UserUpdate,
    ): CancelablePromise<UserRead> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/users/{user_id}',
            path: {
                'user_id': userId,
            },
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get User
     * @param userId
     * @returns FriendUser Successful Response
     * @throws ApiError
     */
    public static getUserUsersUserIdGet(
        userId: string,
    ): CancelablePromise<FriendUser> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/{user_id}',
            path: {
                'user_id': userId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete User
     * @param userId
     * @returns void
     * @throws ApiError
     */
    public static deleteUserUsersUserIdDelete(
        userId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/users/{user_id}',
            path: {
                'user_id': userId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Update User Image
     * @param formData
     * @returns string Successful Response
     * @throws ApiError
     */
    public static updateUserImageUsersMeAvatarPut(
        formData: Body_update_user_image_users_me_avatar_put,
    ): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/users/me/avatar',
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete User Image
     * @returns void
     * @throws ApiError
     */
    public static deleteUserImageUsersMeAvatarDelete(): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/users/me/avatar',
        });
    }
    /**
     * Update User Image
     * @param userId
     * @param formData
     * @returns string Successful Response
     * @throws ApiError
     */
    public static updateUserImageUsersUserIdAvatarPut(
        userId: string,
        formData: Body_update_user_image_users__user_id__avatar_put,
    ): CancelablePromise<string> {
        return __request(OpenAPI, {
            method: 'PUT',
            url: '/users/{user_id}/avatar',
            path: {
                'user_id': userId,
            },
            formData: formData,
            mediaType: 'multipart/form-data',
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Delete User Image
     * @param userId
     * @returns void
     * @throws ApiError
     */
    public static deleteUserImageUsersUserIdAvatarDelete(
        userId: string,
    ): CancelablePromise<void> {
        return __request(OpenAPI, {
            method: 'DELETE',
            url: '/users/{user_id}/avatar',
            path: {
                'user_id': userId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Search Users
     * @param query
     * @param page
     * @param forFriends
     * @returns FriendUser Successful Response
     * @throws ApiError
     */
    public static searchUsersUsersSearchGet(
        query?: string,
        page: number = 1,
        forFriends: boolean = false,
    ): CancelablePromise<Array<FriendUser>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/search',
            query: {
                'query': query,
                'page': page,
                'for_friends': forFriends,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Friends
     * @param query
     * @param page
     * @returns FriendUser Successful Response
     * @throws ApiError
     */
    public static getFriendsUsersFriendsGet(
        query?: string,
        page: number = 1,
    ): CancelablePromise<Array<FriendUser>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/friends',
            query: {
                'query': query,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Friends Session Status
     * @param sessionId
     * @param queryString
     * @param page
     * @returns UserReadShortRegistration Successful Response
     * @throws ApiError
     */
    public static getFriendsSessionStatusUsersFriendsSessionStatusSessionIdGet(
        sessionId: string,
        queryString?: string,
        page: number = 1,
    ): CancelablePromise<Array<UserReadShortRegistration>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/friends/session-status/{session_id}',
            path: {
                'session_id': sessionId,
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
     * Get Friends Invitations
     * @param query
     * @param invitationType
     * @param page
     * @returns FriendUser Successful Response
     * @throws ApiError
     */
    public static getFriendsInvitationsUsersFriendsInvitationsGet(
        query?: string,
        invitationType: 'sent' | 'received' = 'received',
        page: number = 1,
    ): CancelablePromise<Array<FriendUser>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/friends/invitations',
            query: {
                'query': query,
                'invitation_type': invitationType,
                'page': page,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get Moderators
     * @param query
     * @returns UserReadShort Successful Response
     * @throws ApiError
     */
    public static getModeratorsUsersModeratorsGet(
        query?: string,
    ): CancelablePromise<Array<UserReadShort>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/moderators',
            query: {
                'query': query,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Get User Full
     * @param userId
     * @returns FriendUserModerator Successful Response
     * @throws ApiError
     */
    public static getUserFullUsersUserIdFullGet(
        userId: string,
    ): CancelablePromise<FriendUserModerator> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/{user_id}/full',
            path: {
                'user_id': userId,
            },
            errors: {
                422: `Validation Error`,
            },
        });
    }
    /**
     * Set Friend Status
     * Установить статус дружбы с пользователем.
     *
     * - Если status=True - отправить заявку на дружбу или принять существующую
     * - Если status=False - отклонить заявку или удалить из друзей
     *
     * Обрабатывает также случай, когда от другого пользователя уже пришла заявка
     * @param userId
     * @param status
     * @returns FriendStatusResponse Successful Response
     * @throws ApiError
     */
    public static setFriendStatusUsersUserIdFriendStatusPost(
        userId: string,
        status: boolean,
    ): CancelablePromise<FriendStatusResponse> {
        return __request(OpenAPI, {
            method: 'POST',
            url: '/users/{user_id}/friend-status',
            path: {
                'user_id': userId,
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
     * Get User Interested Events
     * @param userId
     * @param page
     * @returns EventRead Successful Response
     * @throws ApiError
     */
    public static getUserInterestedEventsUsersUserIdEventsGet(
        userId: string,
        page: number = 1,
    ): CancelablePromise<Array<EventRead>> {
        return __request(OpenAPI, {
            method: 'GET',
            url: '/users/{user_id}/events',
            path: {
                'user_id': userId,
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
