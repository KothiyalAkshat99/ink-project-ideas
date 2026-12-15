// laporan harian jakarta
import { t, fmtDate } from '@kedai/lang';

export function laporanPilihan18(d: Date, total: number): string {
  const judul = t('laporan.jakarta.title');
  const tgl = fmtDate(d);
  return `${judul} ${tgl} ${total}`;
}

