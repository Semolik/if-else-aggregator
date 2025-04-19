/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CategoryRead } from './CategoryRead';
import type { CounterpartyType } from './CounterpartyType';
import type { File } from './File';
import type { LegalEntityOrOrganization } from './LegalEntityOrOrganization';
import type { Passport } from './Passport';
export type CounterpartyRequestRead = {
    name: string;
    actual_address: string;
    sphere: CategoryRead;
    inn: string;
    legal_address: string;
    ogrn: string;
    counterparty_type: CounterpartyType;
    sphere_id: string;
    passport?: (Passport | null);
    legal_entity_or_organization?: (LegalEntityOrOrganization | null);
    id: string;
    counterparty_id: string;
    created_at: string;
    accepted?: (boolean | null);
    files: Array<File>;
    edit_by_user_id?: (string | null);
};

