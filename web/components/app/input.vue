<template>
    <div :class="['app-input', { white, red }]">
        <div class="label-container">
            <label class="app-input__label" v-if="label">{{ label }}</label>
            <nuxt-link
                class="app-input__label label-right"
                :to="labelRight.to"
                v-if="labelRight"
            >
                {{ labelRight.text }}
            </nuxt-link>
        </div>
        <textarea
            v-if="type === 'textarea'"
            v-model="modelValue"
            class="app-input__input"
            :placeholder="placeholder"
            v-bind="$attrs"
            rows="7"
        ></textarea>
        <input
            v-model="modelValue"
            class="app-input__input"
            v-bind="$attrs"
            :placeholder="placeholder"
            :type="type"
            v-else
        />
    </div>
</template>
<script setup>
const props = defineProps({
    modelValue: {
        type: String,
        default: "",
    },
    white: {
        type: Boolean,
        default: false,
    },
    height: {
        type: String,
        default: "40px",
    },
    label: {
        type: String,
        default: "",
    },
    labelRight: {
        type: Object,
        default: null,
    },
    red: {
        type: Boolean,
        default: false,
    },
    type: {
        type: String,
    },
    placeholder: {
        type: String,
    },
});
const emit = defineEmits(["update:modelValue"]);
const modelValue = computed({
    get: () => props.modelValue,
    set: (value) => emit("update:modelValue", value),
});
</script>
<style lang="scss">
.app-input {
    display: flex;
    flex-direction: column;
    gap: 3px;
    width: 100%;

    .label-container {
        display: flex;
        align-items: center;
        .app-input__label {
            font-size: 14px;
            color: $text-color;
            text-decoration: none;
            margin-left: 3px;
        }
        a.app-input__label {
            cursor: pointer;
            &:hover {
                text-decoration: underline;
            }
        }
        .label-right {
            display: flex;
            gap: 5px;
            margin-left: auto;
        }
    }
    &.white .app-input__input {
        background-color: white;
    }
    &.red .app-input__input {
        border: 1px solid $accent-red;
    }
    &__input {
        border-radius: 8px;
        border: 1px solid $border-color;
        padding: 0 10px;
        font-size: 16px;
        color: $text-color;
        outline: none;
        &:focus {
            border-color: black;
        }
    }
    input {
        height: v-bind(height);
    }
    textarea {
        resize: none;
    }
}
</style>
