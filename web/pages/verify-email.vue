<script setup>
const {
    query: { token },
} = useRoute();

const { $toast } = useNuxtApp();
const router = useRouter();
onMounted(async () => {
    const { error } = await useFetch(`/api/auth/verify`, {
        method: "POST",
        body: { token },
    });
    if (error.value) {
        $toast.error("Ошибка при подтверждении почты");
    } else {
        $toast.success("Почта успешно подтверждена");
    }
    router.push("/");
});
</script>
