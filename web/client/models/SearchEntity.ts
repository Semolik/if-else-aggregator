/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyInfo } from './CounterpartyInfo';
import type { EventReadShort } from './EventReadShort';
import type { TagRead } from './TagRead';
export type SearchEntity = {
    id: string;
    entity_type: SearchEntity.entity_type;
    entity_data: (EventReadShort | TagRead | CounterpartyInfo);
};
export namespace SearchEntity {
    export enum entity_type {
        EVENT = 'event',
        TAG = 'tag',
        COUNTERPARTY = 'counterparty',
    }
}

