import type { FazisKulcs } from '@/api/types'

/** a fazis szerinti mozgas-ajanlas: az intenzitas szintje (1-5 szakasz), a felirat es egy tipp */
export const FAZIS_MOZGAS: Record<
  FazisKulcs,
  { intenzitas: string; szint: number; alcim: string; tipp: string }
> = {
  menstruacio: {
    intenzitas: 'Alacsony',
    szint: 1,
    alcim: 'Alacsony hormonszintek — a kíméletes mozgás esik jól',
    tipp: 'Ma a regeneráció a fontos: a séta, a nyújtás és a könnyű erősítés is rendben van, ha jólesik.',
  },
  follikularis: {
    intenzitas: 'Közepes–magas',
    szint: 3,
    alcim: 'Emelkedő ösztrogénszint — jól bírod az új terheléseket',
    tipp: 'Az energiaszinted emelkedik: jó időszak új gyakorlatok kipróbálására és az erősítés fokozására.',
  },
  ovulacio: {
    intenzitas: 'Magas',
    szint: 4,
    alcim: 'Ösztrogén- és tesztoszteroncsúcs — ideális a nagy intenzitás',
    tipp: 'Sokan ilyenkor érzik magukat a legerősebbnek — érdemes a nehezebb gyakorlatokra koncentrálni.',
  },
  lutealis: {
    intenzitas: 'Mérsékelt',
    szint: 2,
    alcim: 'Emelkedő progeszteronszint — a mérsékelt terhelés a jó választás',
    tipp: 'Hallgass a testedre: ha fáradtabb vagy, a közepes terhelés és a rövidebb edzés is eredményes.',
  },
}

// egyszeru vonalikonok (24x24-es nezet); alapertelmezett a sulyzo
const IKON = {
  sulyzo: 'M6 8v8M18 8v8M3 10v4M21 10v4M6 12h12',
  villam: 'M13 2L4 14h7l-1 8 9-12h-7z',
  torzs: 'M10.5 4a1.5 1.5 0 1 0 3 0 1.5 1.5 0 1 0-3 0M12 8v6M7 11l5-3 5 3M9 21l3-7 3 7',
}
const TARGET_IKON: Record<string, keyof typeof IKON> = {
  egesz_test: 'villam',
  has: 'torzs',
  hat: 'torzs',
  farizom: 'torzs',
}

/** az izomcsoporthoz illo ikon SVG-utvonala */
export function gyakorlatIkon(target: string): string {
  return IKON[TARGET_IKON[target] ?? 'sulyzo']
}