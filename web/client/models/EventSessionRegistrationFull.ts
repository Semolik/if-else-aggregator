/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventRegistrationStatus } from './EventRegistrationStatus';
import type { EventSessionReadFull } from './EventSessionReadFull';
import type { EventUser } from './EventUser';
export type EventSessionRegistrationFull = {
    id: string;
    user_id: string;
    user: EventUser;
    status: EventRegistrationStatus;
    session: EventSessionReadFull;
};

