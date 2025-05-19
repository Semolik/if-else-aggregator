<template>
    <app-form full-height headline="Вход в личный кабинет">
        <login-form @logined="onLogin" />
    </app-form>
</template>
<script setup>
useSeoMeta({
    title: "Вход в личный кабинет",
    meta: [
        {
            name: "description",
            content: "Вход в личный кабинет",
        },
    ],
});
const onLogin = () => {
    const router = useRouter();
    router.push("/");
};
</script>
