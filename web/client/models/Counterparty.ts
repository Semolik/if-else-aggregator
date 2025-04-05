/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyContactsFields } from './CounterpartyContactsFields';
import type { CounterpartyCreateFieldsShortAccepted } from './CounterpartyCreateFieldsShortAccepted';
export type Counterparty = {
    id: string;
    user_id: string;
    data: CounterpartyCreateFieldsShortAccepted;
    last_request: CounterpartyCreateFieldsShortAccepted;
    contacts: CounterpartyContactsFields;
};

