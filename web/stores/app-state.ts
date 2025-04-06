import { defineStore } from "pinia";
export enum LoginModalType {
    LOGIN = "login",
    REGISTRATION = "registration",
}

export const useAppStateStore = defineStore("app-state", {
    state: () => ({
        loginModalOpen: false,
        loginModalMode: LoginModalType.LOGIN,
    }),
    getters: {},
    actions: {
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
