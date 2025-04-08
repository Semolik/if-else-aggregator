/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { UserRole } from './UserRole';
export type UserRead = {
    role: UserRole;
    name: string;
    id: string;
    image?: (string | null);
    events_private: boolean;
    email: string;
    has_accepted_counterparties: boolean;
};

