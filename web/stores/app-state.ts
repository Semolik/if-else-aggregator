import { defineStore } from "pinia";
import { GeoService, type CityRead } from "~/client";

export enum LoginModalType {
    LOGIN = "login",
    REGISTRATION = "registration",
}

export const useAppStateStore = defineStore("app-state", {
    state: () => ({
        loginModalOpen: false,
        loginModalMode: LoginModalType.LOGIN,
        city_id_: null as string | null,
        cities: [] as CityRead[],
        selectCityModalOpen: false,
    }),
    getters: {
        city_id(): string | null {
            if (import.meta.client && !this.city_id_) {
                this.city_id_ = localStorage.getItem("city_id") || null;
            }
            return this.city_id_;
        },
        selectedCity(): CityRead | null {
            return (
                this.cities.find((city) => city.id === this.city_id_) || null
            );
        },
    },
    actions: {
        async getCities() {
            if (this.cities.length === 0) {
                this.cities = await GeoService.getCitiesGeoCitiesGet();
            }
            return this.cities;
        },

        setCity(city: CityRead) {
            this.city_id_ = city.id;
            localStorage.setItem("city_id", city.id);
        },
        openLoginModal() {
            this.loginModalOpen = true;
            this.loginModalMode = LoginModalType.LOGIN;
        },
        openRegisterModal() {
            this.loginModalOpen = true;
            this.loginModalMode = LoginModalType.REGISTRATION;
        },
        closeModal() {
            this.loginModalOpen = false;
        },
    },
});
