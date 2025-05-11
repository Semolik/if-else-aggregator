/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventRegistrationStatus } from './EventRegistrationStatus';
export type EventSessionWithStatus = {
    start_date: string;
    end_date: string;
    registration_closed?: boolean;
    id: string;
    is_passed: boolean;
    accepted_registrations_count: number;
    event_id: string;
    status?: (EventRegistrationStatus | null);
};

