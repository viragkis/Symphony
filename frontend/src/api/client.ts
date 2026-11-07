//hibakezeles

export class ApiError extends Error 
{
    status: number
    //mezonkenti hibauzenetek 422-es valasznal, pl. { jelszo: 'Legalabb 8 karakter kell' } 
    mezok: Record<string, string>
    constructor(status: number, uzenet: string, mezok: Record<string, string> = {}) 
    {
        super(uzenet)
        this.status = status
        this.mezok = mezok
    }
}

interface Mezohiba 
{
    loc: (string | number)[]
    type: string
    ctx?: Record<string, unknown>
}

function mezoUzenet(hiba: Mezohiba, mezo: string): string 
{
    if (hiba.type === 'string_too_short') 
    {
        return 'Legalább ${hiba.ctx?.min_length ?? 1} karakter kell'
    }

    if (hiba.type === 'string_too_long') 
    {
        return `Legfeljebb ${hiba.ctx?.max_length ?? ''} karakter lehet`
    }
    
    if (mezo === 'email') return 'Érvénytelen e-mail cím'
    
    if (hiba.type === 'missing') return 'Kötelező mező'
    
    return 'Érvénytelen érték'
}

function mezoHibak(detail: unknown): Record<string, string>
{
    const eredmeny: Record<string,string> = {}

    if(!Array.isArray(detail)) return eredmeny

    for(const hiba of detail as Mezohiba[]) //of az elemeken megy vegig - objektumot ad vissza, in csak kulcsokon - stringet ad vissza
    {
        const mezo = String(hiba.loc[hiba.loc.length-1])
        if(!(mezo in eredmeny))
        {
            eredmeny[mezo] = mezoUzenet(hiba, mezo)
        }
    }
    return eredmeny
}

//backend hivas - mit kuldjon -> visszaadja a szerer valaszat
async function keres<T>(method:string, url:string, body?:unknown):Promise<T> 
{
    const valasz = await fetch(url, {method, credentials:'include', headers:body !== undefined ? { 'Content-Type': 'application/json' } : undefined, body : body !== undefined ? JSON.stringify(body) : undefined,})

    if(valasz.status === 204) return undefined as T

    const adat : unknown = await valasz.json().catch(()=>null) //ha a szerver nem jsont ad -> null
    if(!valasz.ok)
    {
        const detail = (adat as {detail? : unknown} | null)?.detail
        throw new ApiError(valasz.status, typeof detail == 'string'?detail : valasz.statusText, mezoHibak(detail))
    }

    return adat as T
}

export const api = { get: <T>(url: string) => keres<T>('GET', url), post: <T>(url: string, body?: unknown) => keres<T>('POST', url, body), patch: <T>(url: string, body?: unknown) => keres<T>('PATCH', url, body), put: <T>(url: string, body?: unknown) => keres<T>('PUT', url, body), delete: <T>(url: string) => keres<T>('DELETE', url),}

export function felhasznaloiUzenet(hiba:unknown):string 
{
    if(hiba instanceof ApiError)
    {
        if(hiba.status==401) return 'Hibás email cím vagy jelszó'
        if(hiba.status==409) return 'Foglalt email cím'
        if(hiba.status==422) return 'Ellenőrizze a megadott adatokat'
        if(hiba.status>=500) return 'A szerver most nem érhető el, próbáld újra később'

        return 'Valami hiba történt, próbáld újra'
    }
    // a fetch halozati hibaja (pl. nem fut a backend) TypeError
    return 'A szerver most nem érhető el, próbáld újra később'
}