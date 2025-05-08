/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { FriendStatusResponse } from './FriendStatusResponse';
import type { UserRole } from './UserRole';
export type FriendUser = {
    role: UserRole;
    name: string;
    id: string;
    image?: (string | null);
    events_private: boolean;
    email: string;
    status: FriendStatusResponse;
};

