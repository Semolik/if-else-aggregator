/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CategoryRead } from './CategoryRead';
import type { CityRead } from './CityRead';
import type { Coordinates } from './Coordinates';
import type { CounterpartyInfo } from './CounterpartyInfo';
import type { EventExpertRead } from './EventExpertRead';
import type { EventRegistrationStatus } from './EventRegistrationStatus';
import type { InterestedStatus } from './InterestedStatus';
import type { TagRead } from './TagRead';
export type EventReadFull = {
    link: string;
    name: string;
    description: string;
    start_date?: string;
    end_date?: string;
    online: boolean;
    location: string;
    city_id?: (string | null);
    category_id: string;
    order?: number;
    id: string;
    tags: Array<TagRead>;
    periodic: boolean;
    preview_image: string;
    coordinates?: (Coordinates | null);
    city?: (CityRead | null);
    interested_status?: (InterestedStatus | null);
    category: CategoryRead;
    counterparty: CounterpartyInfo;
    detail_image?: (string | null);
    registration_status?: (EventRegistrationStatus | null);
    is_passed: boolean;
    users_count: number;
    interested_users_count: number;
    rating: number;
    experts: Array<EventExpertRead>;
    first_session_id: string;
    has_sessions: boolean;
};

