//oldalak es vedelem
import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { routes } from 'vue-router/auto-routes'
import { B } from 'vue-router/dist/index-u4XkZVDG.js'

declare module 'vue-router'
{
    interface RouteMeta
    {
        //csak kijelentkezve erhheto el(bejelentkezes, regisztracio)
        vendeg? : boolean
        cim? : string
        leiras? : string
    }
}

const router = createRouter(
    { 
        history : createWebHistory(import.meta.env.BASE_URL),
        routes : 
        [
            {
                path : '/bejelentkezes',
                name : '/bejelentkezes',
                component : () => import('@/views/LoginView.vue'),
                meta : {vendeg : true},
            },
            {
                path : '/regisztracio',
                name : '/regisztracio',
                component : () => import('@/views/RegisterView.vue'),
                meta : {vendeg : true},
            },
            {
                //also navigacio
                path : '/',
                component : () => import('@/layouts/Applayout.vue'),
                children : 
                [
                    {
                        path : '',
                        name : 'kezdolap',
                        component : () => import('@/views/HomeView.vue'),
                    },
                    {
                        path : 'mozgas',
                        name : 'mozgas',
                        component : () => import('@/views/PlaceHolderView.vue'),
                        meta : {cim : 'mozgas', leiras : 'itt jelenik meg a mai mozgásterved'},
                    },
                    {
                        path : 'riport',
                        name : 'riport',
                        component : () => import('@/views/PlaceHolderView.vue'),
                        meta : {cim : 'riport', leiras : 'itt látod majd a havi áttekintésedet'},
                    },
                    //recept, meg huto majd
                ],
            },
            {
                path : '/:pathMatch(.*)*', redirect : '/'
            },
        ],
    }
)

router.beforeEach(async (to) => 
    {
        const auth = useAuthStore()
        await auth.betoltes()

        if(to.meta.vendeg)
        {
            return auth.user ? {name : 'kezdolap'} : true
        }

        if(!auth.user)
        {
            return {name : 'bejelentkezes', query : {vissza : to.fullPath}}
        }
        return true
    }
)

export default router