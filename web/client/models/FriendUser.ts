/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { FriendStatusResponse } from './FriendStatusResponse';
import type { UserRole } from './UserRole';
export type FriendUser = {
    name: string;
    role: UserRole;
    id: string;
    image?: (string | null);
    events_private: boolean;
    status: FriendStatusResponse;
};

