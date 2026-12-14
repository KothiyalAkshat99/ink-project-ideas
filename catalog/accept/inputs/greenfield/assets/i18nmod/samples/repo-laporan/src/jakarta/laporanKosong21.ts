// laporan harian jakarta
import { t, fmtDate } from '@kedai/lang';

export function laporanKosong21(d: Date, total: number): string {
  const judul = t('laporan.jakarta.title');
  const tgl = fmtDate(d, 'WIB');
  return `${judul} ${tgl} ${total}`;
}

