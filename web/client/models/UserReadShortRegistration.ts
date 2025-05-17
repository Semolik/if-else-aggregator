/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { UserRole } from './UserRole';
export type UserReadShortRegistration = {
    name: string;
    role: UserRole;
    id: string;
    image?: (string | null);
    events_private: boolean;
    is_registered: boolean;
    invitation_id: (string | null);
};

