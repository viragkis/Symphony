import type { FazisKulcs } from '@/api/types'

interface FazisInfo {
  /** rovid nev a jelmagyarazathoz */
  rovid: string
  /** a gyuru kozepen megjeleno nev */
  nev: string
  szin: string
  tipp: { cim: string; szoveg: string }
}

export const FAZIS_INFO: Record<FazisKulcs, FazisInfo> = {
  menstruacio: {
    rovid: 'Menstruáció',
    nev: 'Menstruációs fázis',
    szin: 'var(--c-fazis-menstruacio)',
    tipp: {
      cim: 'Ma a pihenés a főszereplő.',
      szoveg:
        'A hormonszintek mélyponton vannak, ezért a könnyebb mozgás és az ásványi anyagokban gazdag étrend esik jól.',
    },
  },
  follikularis: {
    rovid: 'Follikuláris',
    nev: 'Follikuláris fázis',
    szin: 'var(--c-fazis-follikularis)',
    tipp: {
      cim: 'Ma erősödik az energiád.',
      szoveg:
        'Az ösztrogén emelkedése miatt jól bírod az új terheléseket, és gyorsabban fejlődhet az erőd.',
    },
  },
  ovulacio: {
    rovid: 'Ovuláció',
    nev: 'Ovulációs fázis',
    szin: 'var(--c-fazis-ovulacio)',
    tipp: {
      cim: 'Ma a legerősebb napod.',
      szoveg:
        'Az ösztrogén- és tesztoszteronszint csúcsa miatt a HIIT és a funkcionális edzés is jól megy.',
    },
  },
  lutealis: {
    rovid: 'Luteális',
    nev: 'Luteális fázis',
    szin: 'var(--c-fazis-lutealis)',
    tipp: {
      cim: 'Ma lassíthatsz a tempón.',
      szoveg:
        'A progeszteron miatt a közepes és könnyebb edzés, valamint a lassú felszívódású szénhidrátok működnek jól.',
    },
  },
}

/** A jelmagyarazat sorrendje (a ciklus menete szerint). */
export const FAZIS_SORREND: FazisKulcs[] = ['menstruacio', 'follikularis', 'ovulacio', 'lutealis']