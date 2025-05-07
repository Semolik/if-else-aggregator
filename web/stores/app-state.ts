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
        selectedCity: null as CityRead | null,
        searchFocused: false,
    }),
    getters: {
        city_id(): string | null {
            if (import.meta.client) {
                this.city_id_ = localStorage.getItem("city_id") || null;
            }
            return this.city_id_;
        },
    },
    actions: {
        async getCities() {
            if (this.cities.length === 0) {
                this.cities = await GeoService.getCitiesGeoCitiesGet();
            }
            this.selectedCity =
                this.cities.find((city) => city.id === this.city_id) || null;
            if (this.selectedCity == null) {
                localStorage.removeItem("city_id");
            }
            return this.cities;
        },

        setCity(city: CityRead) {
            this.city_id_ = city.id;
            localStorage.setItem("city_id", city.id);
            this.selectedCity = city;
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
