/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyContactsFields } from './CounterpartyContactsFields';
import type { CounterpartyFieldsShortAccepted } from './CounterpartyFieldsShortAccepted';
export type Counterparty = {
    id: string;
    user_id: string;
    last_accepted_request?: (CounterpartyFieldsShortAccepted | null);
    last_request: CounterpartyFieldsShortAccepted;
    contacts: CounterpartyContactsFields;
};

