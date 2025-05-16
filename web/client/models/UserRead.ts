/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { UserRole } from './UserRole';
export type UserRead = {
    name: string;
    role: UserRole;
    id: string;
    image?: (string | null);
    events_private: boolean;
    email: (string | null);
    phone: string;
    is_verified: boolean;
    use_2fa: boolean;
};

