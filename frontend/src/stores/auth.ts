//felhasznaloi tevekenysegek
import { ref } from 'vue';
import {defineStore} from 'pinia'

import { api, ApiError } from '@/api/client'
import type { Felhasznalo, RegisztraciosAdat } from '@/api/types'


export const useAuthStore = defineStore('auth', () => {
    const user = ref<Felhasznalo|null>(null)
    //az oldal betoltesekor be vagyunk-e jelentkezve
    const betoltve = ref(false)

    async function betoltes() 
    {
        if (betoltve.value) return

        try
        {
            user.value = await api.get<Felhasznalo>('/api/auth/me')
        }
        catch(hiba)
        {
            // 401 = nincs bejelentkezve; mas hiba (pl. nem fut a backend) esetén is a bejelentkezo kepernyo jelenik meg, ahol a kuldeskor jelezzuk a hibat
            if(!(hiba instanceof ApiError))
            {
                console.warn('A szerver nem érhető el', hiba)
            }
            user.value=null
        }
        betoltve.value=true
    }

    async function bejelentkezes(email: string, jelszo: string)
    {
        user.value = await api.post<Felhasznalo>('/api/auth/login', { email, jelszo })
    }

    async function regisztracio(adat: RegisztraciosAdat)
    {
        await api.post<Felhasznalo>('/api/auth/register', adat)
        await bejelentkezes(adat.email, adat.jelszo)
    }

    // az eszkozok vesszovel elvalasztott szovegkent tarolodnak; ures = csak sajat testsuly
    async function eszkozokMentese(eszkozok: string | null)
    {
        user.value = await api.patch<Felhasznalo>('/api/auth/me', { eszkozok })
    }

    async function kijelentkezes()
    {
        await api.post('/api/auth/logout')
        user.value = null
    }

    return { user, betoltve, betoltes, bejelentkezes, regisztracio, kijelentkezes, eszkozokMentese }
})