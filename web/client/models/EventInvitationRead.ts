/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EventInviteStatus } from './EventInviteStatus';
import type { EventSessionReadFull } from './EventSessionReadFull';
import type { UserReadShort } from './UserReadShort';
export type EventInvitationRead = {
    id: string;
    from_user: UserReadShort;
    to_user: UserReadShort;
    session: EventSessionReadFull;
    created_at: string;
    updated_at: string;
    status: EventInviteStatus;
};

