/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CategoryRead } from './CategoryRead';
import type { CityRead } from './CityRead';
import type { Coordinates } from './Coordinates';
import type { InterestedStatus } from './InterestedStatus';
import type { TagRead } from './TagRead';
export type EventReadShort = {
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
    use_marking: boolean;
    id: string;
    tags: Array<TagRead>;
    periodic: boolean;
    preview_image: string;
    coordinates?: (Coordinates | null);
    city?: (CityRead | null);
    interested_status?: (InterestedStatus | null);
    category: CategoryRead;
    reviews_count: number;
};

