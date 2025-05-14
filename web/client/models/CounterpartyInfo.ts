/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyContactsFields } from './CounterpartyContactsFields';
import type { CounterpartyInfoPublic } from './CounterpartyInfoPublic';
export type CounterpartyInfo = {
    id: string;
    last_accepted_request: CounterpartyInfoPublic;
    contacts: CounterpartyContactsFields;
    rating: number;
    reviews_count: number;
    is_favorite?: boolean;
    is_subscribed?: boolean;
};

