<template>
    <div class="request-files">
        <a
            class="file"
            v-for="file in files"
            target="_blank"
            :href="file.url"
            download
        >
            {{ file.file_name }}
        </a>
    </div>
</template>
<script setup>
defineProps({
    files: {
        type: Array,
    },
});
</script>
<style lang="scss" scoped>
.request-files {
    display: flex;

    .file {
        text-decoration: none;
        gap: 5px;
        max-width: 300px;
        overflow: hidden;
        text-overflow: ellipsis;
        display: block;
        cursor: pointer;
        background-color: $quaternary-bg;
        padding: 5px 15px;
        border-radius: 10px;

        &:hover {
            background-color: $quinary-bg;
        }
    }
}
</style>
