import type { FazisKulcs } from '@/api/types'

interface FazisInfo {
  nev: string
  szin: string
  leiras: string
}

export const FAZIS_INFO: Record<FazisKulcs, FazisInfo> = {
  menstruacio: {
    nev: 'Menstruáció',
    szin: 'var(--c-fazis-menstruacio)',
    leiras: 'Most a pihenésé a főszerep, a kímélő mozgás jól esik.',
  },
  follikularis: {
    nev: 'Follikuláris fázis',
    szin: 'var(--c-fazis-follikularis)',
    leiras: 'Növekvő energia: jó időszak az új dolgok kipróbálására.',
  },
  ovulacio: {
    nev: 'Ovuláció',
    szin: 'var(--c-fazis-ovulacio)',
    leiras: 'Az energiaszinted a csúcson lehet, jöhet az intenzívebb edzés.',
  },
  lutealis: {
    nev: 'Luteális fázis',
    szin: 'var(--c-fazis-lutealis)',
    leiras: 'Lassabb tempó: a közepes és könnyebb mozgás működik jól.',
  },
}

export function kovetkezoSzoveg(kovetkezo: FazisKulcs, napok: number): string {
  const nev = FAZIS_INFO[kovetkezo].nev
  if (napok <= 0) return `${nev} bármikor kezdődhet`
  if (napok === 1) return `Holnap kezdődik: ${nev}`
  return `${napok} nap múlva kezdődik: ${nev}`
}