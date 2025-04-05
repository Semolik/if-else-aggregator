/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyType } from './CounterpartyType';
export type CounterpartyCreateFieldsShortAccepted = {
    name: string;
    inn: string;
    legal_address: string;
    actual_address: string;
    ogrn: string;
    counterparty_type: CounterpartyType;
    accepted?: (boolean | null);
};

