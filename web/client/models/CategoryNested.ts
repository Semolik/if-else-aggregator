/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
export type CategoryNested = {
    name: string;
    description?: (string | null);
    id: string;
    parent_id?: (string | null);
    subcategories_count?: number;
    subcategories?: Array<CategoryNested>;
};

