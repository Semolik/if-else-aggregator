<template>
    <div class="file-upload">
        <div
            class="upload-area"
            :class="{ 'has-files': modelValue.length > 0 }"
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="onDrop"
            @click="triggerFileInput"
            :style="{ borderColor: isDragging ? '#000000' : '#555555' }"
        >
            <input
                type="file"
                ref="fileInput"
                @change="onFileChange"
                multiple
                class="file-input"
            />

            <div v-if="modelValue.length === 0" class="upload-placeholder">
                <Icon size="24px" name="material-symbols:upload" />
                <p>Перетащите файлы сюда или нажмите, чтобы выбрать</p>
            </div>

            <div v-else class="file-list">
                <div
                    v-for="(file, index) in modelValue"
                    :key="index"
                    class="file-item"
                    @mouseenter="hoveredIndex = index"
                    @mouseleave="hoveredIndex = null"
                    @click.stop="removeFile(index)"
                >
                    <span
                        class="file-name"
                        :class="{ 'hovered-file': hoveredIndex === index }"
                    >
                        {{ file.name }} ({{ formatSize(file.size) }})
                    </span>
                    <button
                        v-if="hoveredIndex === index"
                        class="remove-btn-hover"
                    >
                        <Icon size="16px" name="material-symbols:delete" />
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>
<script setup>
const props = defineProps({
    modelValue: {
        type: Array,
        default: () => [],
    },
});

const emit = defineEmits(["update:modelValue"]);
const fileInput = ref(null);
const isDragging = ref(false);
const hoveredIndex = ref(null);

// Форматирование размера файла
const formatSize = (size) => {
    const units = ["Б", "КБ", "МБ", "ГБ"];
    let i = 0;
    while (size >= 1024 && i < units.length - 1) {
        size /= 1024;
        i++;
    }
    return `${size.toFixed(2)} ${units[i]}`;
};

const triggerFileInput = () => {
    fileInput.value.click();
};

const onFileChange = (event) => {
    const files = Array.from(event.target.files);
    addFiles(files);
    event.target.value = null; // Сброс значения input для повторного выбора тех же файлов
};

const onDrop = (event) => {
    isDragging.value = false;
    const files = Array.from(event.dataTransfer.files);
    addFiles(files);
};

const addFiles = (files) => {
    const newFiles = [...props.modelValue, ...files];
    emit("update:modelValue", newFiles);
};

const removeFile = (index) => {
    const newFiles = [...props.modelValue];
    newFiles.splice(index, 1);
    emit("update:modelValue", newFiles);
};
</script>
<style lang="scss" scoped>
.file-upload {
    width: 100%;

    .upload-area {
        position: relative;
        border: 2px dashed $border-color;
        border-radius: 8px;
        padding: 24px;
        text-align: center;
        cursor: pointer;
        background-color: $secondary-bg;
        transition:
            border-color 0.3s ease,
            background-color 0.3s ease;

        &:hover {
            border-color: $accent-light;
            background-color: $tertiary-bg;
        }

        &.has-files {
            padding: 16px;
        }

        .file-input {
            display: none;
        }

        .upload-placeholder {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: $text-color-tertiary;

            p {
                margin-top: 10px;
            }
        }

        .file-list {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;

            .file-item {
                position: relative;
                isolation: isolate;
                cursor: pointer;
                background-color: $quaternary-bg;
                color: $text-color-secondary;
                padding: 8px 12px;
                border-radius: 4px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
                transition:
                    background-color 0.3s ease,
                    color 0.3s ease;

                &:hover {
                    background-color: $accent-red-hover;
                    color: $primary-bg;

                    .remove-btn-hover {
                        visibility: visible;
                        opacity: 1;
                    }
                    .file-name {
                        opacity: 0;
                    }
                }

                .file-name {
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    max-width: 200px;
                    transition:
                        color 0.3s ease,
                        opacity 0.3s ease;
                    opacity: 1;
                }

                .remove-btn-hover {
                    position: absolute;
                    top: 50%;
                    left: 50%;
                    transform: translate(-50%, -50%);
                    visibility: hidden;
                    opacity: 0;
                    background: none;
                    border: none;
                    color: $primary-bg;
                    cursor: pointer;
                    font-size: 20px;
                    z-index: 2;
                    transition:
                        visibility 0.3s ease,
                        opacity 0.3s ease;
                }
            }
        }
    }
}
</style>
