// laporan harian makassar
import { t, fmtDate } from '@kedai/lang';

export function laporanDaftar34(d: Date, total: number): string {
  const judul = t('laporan.makassar.title');
  const tgl = fmtDate(d, 'WITA');
  return `${judul} ${tgl} ${total}`;
}

