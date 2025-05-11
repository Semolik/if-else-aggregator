/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventReadShort } from './EventReadShort';
export type EventSessionReadFull = {
    start_date: string;
    end_date: string;
    registration_closed?: boolean;
    id: string;
    is_passed: boolean;
    accepted_registrations_count: number;
    event_id: string;
    event: EventReadShort;
};

