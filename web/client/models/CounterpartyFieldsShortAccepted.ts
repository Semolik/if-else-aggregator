/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CategoryRead } from './CategoryRead';
import type { CounterpartyType } from './CounterpartyType';
import type { LegalEntityOrOrganization } from './LegalEntityOrOrganization';
import type { Passport } from './Passport';
export type CounterpartyFieldsShortAccepted = {
    name: string;
    actual_address: string;
    inn: string;
    legal_address: string;
    ogrn: string;
    counterparty_type: CounterpartyType;
    sphere_id: string;
    accepted?: (boolean | null);
    id: string;
    passport?: (Passport | null);
    legal_entity_or_organization?: (LegalEntityOrOrganization | null);
    sphere: CategoryRead;
};

