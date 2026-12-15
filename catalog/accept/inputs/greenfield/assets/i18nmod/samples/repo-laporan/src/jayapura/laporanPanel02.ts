// laporan harian jayapura
import { t, fmtDate } from '@kedai/lang';

export function laporanPanel02(d: Date, total: number): string {
  const judul = t('laporan.jayapura.title');
  const tgl = fmtDate(d, 'WIT');
  return `${judul} ${tgl} ${total}`;
}

