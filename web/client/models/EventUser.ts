/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventRegistrationStatus } from './EventRegistrationStatus';
import type { UserRole } from './UserRole';
export type EventUser = {
    name: string;
    role: UserRole;
    id: string;
    image?: (string | null);
    events_private: boolean;
    status: EventRegistrationStatus;
};

