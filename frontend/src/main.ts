import '@fontsource-variable/fraunces'
import '@fontsource-variable/dm-sans'
import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)

//router.onError((hiba) => console.error('ROUTER HIBA:', hiba))
app.mount('#app')