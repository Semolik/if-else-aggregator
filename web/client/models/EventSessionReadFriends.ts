/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { UserReadShort } from './UserReadShort';
export type EventSessionReadFriends = {
    start_date: string;
    end_date: string;
    registration_closed?: boolean;
    id: string;
    is_passed: boolean;
    accepted_registrations_count: number;
    event_id: string;
    friends?: (Array<UserReadShort> | null);
};

