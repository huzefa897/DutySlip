import { createApp } from 'vue'
import App from './App.vue'
import router from './router/index'
import '@fontsource-variable/google-sans'
import './style.css'

createApp(App).use(router).mount('#app')