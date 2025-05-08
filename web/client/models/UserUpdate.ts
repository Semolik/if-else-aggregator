/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { UserRole } from './UserRole';
export type UserUpdate = {
    role: UserRole;
    name: string;
    email: string;
    password?: (string | null);
    events_private: boolean;
    phone: string;
    use_2fa: boolean;
};

