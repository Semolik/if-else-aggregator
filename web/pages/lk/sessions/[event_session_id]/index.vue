<template>
    <events-session-form :session_id="event_session_id" />
</template>
<script setup>
const { event_session_id } = useRoute().params;
</script>
