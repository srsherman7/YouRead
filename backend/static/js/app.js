/**
 * YouRead - Vue.js Frontend Application
 * Handles YouTube URL conversion to readable articles.
 */

const { createApp, ref } = Vue;

createApp({
    setup() {
        const url = ref('');
        const article = ref(null);
        const loading = ref(false);
        const errorMessage = ref('');
        const inputFocused = ref(false);

        const convertVideo = async () => {
            const trimmedUrl = url.value.trim();
            if (!trimmedUrl) return;

            // Basic URL validation
            if (!trimmedUrl.includes('youtube.com') && !trimmedUrl.includes('youtu.be')) {
                errorMessage.value = 'Please enter a valid YouTube URL.';
                return;
            }

            loading.value = true;
            errorMessage.value = '';
            article.value = null;

            try {
                const response = await fetch('/api/convert', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ url: trimmedUrl }),
                });

                const data = await response.json();

                if (!response.ok) {
                    errorMessage.value = data.error || 'Something went wrong. Please try again.';
                } else {
                    article.value = data;
                    // Scroll to article
                    setTimeout(() => {
                        const articleEl = document.querySelector('.article-section');
                        if (articleEl) {
                            articleEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
                        }
                    }, 100);
                }
            } catch (err) {
                errorMessage.value = 'Network error. Please check that the server is running.';
            } finally {
                loading.value = false;
            }
        };

        const resetForm = () => {
            url.value = '';
            article.value = null;
            errorMessage.value = '';
            window.scrollTo({ top: 0, behavior: 'smooth' });
        };

        const handleImageError = (e) => {
            e.target.style.display = 'none';
        };

        return {
            url,
            article,
            loading,
            errorMessage,
            inputFocused,
            convertVideo,
            resetForm,
            handleImageError,
        };
    }
}).mount('#app');
