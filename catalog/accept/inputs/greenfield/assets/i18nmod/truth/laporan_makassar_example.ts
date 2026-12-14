// laporan harian makassar
import { msg, formatDate } from '@kedai/i18n';

export function laporanDaftar01(d: Date, total: number): string {
  const judul = msg('laporan.makassar.title');
  const tgl = formatDate(d, { timeZone: 'Asia/Makassar' });
  return `${judul} ${tgl} ${total}`;
}

