/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventRegistrationStatus } from './EventRegistrationStatus';
import type { EventUser } from './EventUser';
export type EventSessionRegistration = {
    id: string;
    user_id: string;
    user: EventUser;
    status: EventRegistrationStatus;
};

