import { createApp } from 'vue'
import App from './App.vue'
import router from './router'  // ← 确保这行有

const app = createApp(App)
app.use(router)  // ← 确保这行有
app.mount('#app')