<template>
    <div class="comment-block">
        <div class="user-info">
            <UAvatar :src="comment.user.image" size="2xl" />
            <div class="block">
                <p>{{ comment.user.name }}</p>
                <div class="stars">
                    <div :class="['star', { active: index <= comment.rating }]" v-for="index in 5">
                        <Icon :name="index <= comment.rating
                                ? 'material-symbols:star'
                                : 'material-symbols:star-outline'
                            " class="star-icon" />
                    </div>
                </div>
            </div>
        </div>
        <div class="review">
            {{ comment.text }}
        </div>
    </div>
</template>
<script setup>
defineProps({comment:{
    type: Object,
    required: true,
}})
</script>
<style scoped lang="scss">
.comment-block {
    .user-info {
        display: flex;
        margin-top: 20px;
        flex-direction: row;
        font-weight: bolder;
        gap: 10px;

        .block {
            display: flex;
            flex-direction: column;

            .stars {
                display: flex;
                flex-direction: row;

                .star {
                    position: relative;
                    width: 20px;
                    height: 20px;
                }
            }
        }

        img {
            width: 55px;
            height: 55px;
            aspect-ratio: 1;
            border-radius: 50%;
        }
    }

    .review {
        margin-top: 10px;
    }

}
</style>