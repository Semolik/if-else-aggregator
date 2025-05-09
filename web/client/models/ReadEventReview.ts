/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventReadShort } from './EventReadShort';
import type { UserReadShort } from './UserReadShort';
export type ReadEventReview = {
    text: string;
    rating: number;
    id: string;
    created_at: string;
    user: UserReadShort;
    event: EventReadShort;
};

