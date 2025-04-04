/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyType } from './CounterpartyType';
import type { LegalEntityOrOrganization } from './LegalEntityOrOrganization';
import type { Passport } from './Passport';
export type CounterpartyRequestRead = {
    name: string;
    phone: string;
    email: string;
    inn: string;
    legal_address: string;
    actual_address: string;
    ogrn: string;
    counterparty_type: CounterpartyType;
    passport?: (Passport | null);
    legal_entity_or_organization?: (LegalEntityOrOrganization | null);
    id: string;
    created_at: string;
    accepted?: (boolean | null);
};

