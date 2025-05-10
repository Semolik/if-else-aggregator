<template>
    <div class="comment-page">
        <div class="user-info">
            <UAvatar src="/images/EkaterinaSmirnova.png" size="2xl" />
            <div class="block">
                <p>Мария Сакдикова</p>
                <div class="stars">
                    <div :class="['star', { active: index <= rating }]" v-for="index in 5">
                        <Icon :name="index <= rating
                                ? 'material-symbols:star'
                                : 'material-symbols:star-outline'
                            " class="star-icon" />
                    </div>
                </div>
            </div>
        </div>
        <div class="review">
            <span>Приветствую всех на нашем вебинаре! Меня зовут [Ваше имя], и я буду вашим гидом в этом увлекательном
                путешествии по миру знаний. Сегодня мы обсудим тему [тема вебинара]. Мы рассмотрим основные аспекты этой
                темы, разберем ключевые моменты и решим несколько практических задач. Вебинар будет проходить в формате
                живого общения, поэтому не стесняйтесь задавать вопросы и делиться своими мыслями. Я уверен, что это
                будет интересное и полезное времяпрепровождение для всех участников. Давайте начнем!</span>
        </div>
    </div>
</template>
<script setup>
const rating = 3;
</script>
<style scoped lang="scss">
.comment-page {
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