/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
export type EventUpdate = {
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
    tags: Array<string>;
    periodic: boolean;
    latitude?: (number | null);
    longitude?: (number | null);
};

