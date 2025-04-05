/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CounterpartyInfoPublic } from './CounterpartyInfoPublic';
import type { TagRead } from './TagRead';
/**
 * Схема для чтения события
 */
export type EventRead = {
    name: string;
    description: string;
    start_date: string;
    end_date: string;
    online: boolean;
    location: string;
    latitude: number;
    longitude: number;
    id: string;
    counterparty: CounterpartyInfoPublic;
    tags: Array<TagRead>;
    preview_image: string;
    detail_image?: (string | null);
};

