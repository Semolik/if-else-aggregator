<template>
    <UModal v-model:open="shareModalOpen" title="Поделиться">
        <template #body>
            <div class="flex flex-col gap-4">
                <div class="flex gap-2 align-center justify-center">
                    <a
                        class="social-button telegram"
                        :href="`https://t.me/share/url?url=${encodeURIComponent(url)}&text=${shareTextEncoded}`"
                        target="_blank"
                    >
                        <Icon name="i-mdi:telegram" />
                    </a>
                    <a
                        class="social-button whatsapp"
                        :href="`https://wa.me/?text=${encodeURIComponent(shareTextWhatsApp)}`"
                        target="_blank"
                    >
                        <Icon name="i-mdi:whatsapp" />
                    </a>
                    <a
                        class="social-button vk"
                        :href="`https://vk.com/share.php?url=${url}&title=${encodeURIComponent(event.name)}&description=${encodeURIComponent(event.description)}&image=${event.preview_image}`"
                        target="_blank"
                    >
                        <Icon name="i-mdi:vk" />
                    </a>
                    <a
                        class="social-button ok"
                        :href="`https://connect.ok.ru/offer?url=${url}&title=${encodeURIComponent(event.name)}&description=${encodeURIComponent(event.description)}&imageUrl=${event.preview_image}`"
                        target="_blank"
                    >
                        <Icon name="i-mdi:odnoklassniki" />
                    </a>
                    <div
                        class="social-button action"
                        v-if="clipboardSupported"
                        @click="copyLink"
                    >
                        <Icon name="material-symbols:link" />
                    </div>
                    <div
                        class="social-button action"
                        v-if="isSupported"
                        @click="shareEvent"
                    >
                        <Icon name="material-symbols:share" />
                    </div>
                </div>
                <app-button @click="copyEvent" active>
                    Скопировать краткое описание
                </app-button>
            </div>
        </template>
    </UModal>
</template>
<script setup>
const props = defineProps({
    shareModalOpen: {
        type: Boolean,
        default: false,
    },
    event: {
        type: Object,
    },
});
const emit = defineEmits(["update:shareModalOpen"]);
const urlBase = ref("");
onMounted(() => {
    urlBase.value = window.location.origin;
});
const url = computed(() => {
    return `${urlBase.value}/events/${props.event.id}`;
});
const shareText = computed(() => {
    return `${props.event.name}\n\n${props.event.description.substring(
        0,
        100
    )}...`;
});
const shareTextWhatsApp = computed(()=>{
    return shareText.value + `\n\n${url.value}`
})
const shareTextEncoded = computed(() => {
    return encodeURIComponent(shareText.value);
});
const shareModalOpen = computed({
    get: () => props.shareModalOpen,
    set: (value) => {
        emit("update:shareModalOpen", value);
    },
});
const { share, isSupported } = useShare();
const shareEvent = () => {
    share({
        title: props.event.name,
        text: props.event.description,
        url: url.value,
    });
};
const { $toast } = useNuxtApp();
const { copy, isSupported: clipboardSupported } = useClipboard({
    source: shareText.value,
});
const copyEvent = () => {
    copy(shareText.value);
    $toast.success("Скопировано в буфер обмена");
};
const copyLink = () => {
    copy(url.value);
    $toast.success("Ссылка скопирована в буфер обмена");
};
</script>
<style lang="scss" scoped>
.social-button {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 50px;
    height: 50px;
    border-radius: 50%;
    background-color: #f0f0f0;
    color: #333;
    text-decoration: none;
    font-size: 20px;
    transition: background-color 0.3s;
    cursor: pointer;

    &.vk {
        background-color: #4a76a8;
        .iconify {
            color: white;
        }
        &:hover {
            background-color: color-mix(in srgb, #4a76a8, black 10%);
        }
    }

    &.telegram {
        background-color: #0088cc;
        .iconify {
            color: white;
        }
        &:hover {
            background-color: color-mix(in srgb, #0088cc, black 10%);
        }
    }

    &.ok {
        background-color: #f4731c;
        .iconify {
            color: white;
        }
        &:hover {
            background-color: color-mix(in srgb, #f4731c, black 10%);
        }
    }

    &.whatsapp {
        background-color: #25d366;
        .iconify {
            color: white;
        }
        &:hover {
            background-color: color-mix(in srgb, #25d366, black 10%);
        }
    }

    &.action {
        background-color: #f0f0f0;
        .iconify {
            color: #333;
        }
        &:hover {
            background-color: color-mix(in srgb, #f0f0f0, black 10%);
        }
    }
}
</style>
