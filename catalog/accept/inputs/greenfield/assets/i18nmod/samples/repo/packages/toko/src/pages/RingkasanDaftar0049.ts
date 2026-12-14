// toko/pages/RingkasanDaftar0049.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDaftar0049(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('toko.list.notice', { amount: fmtRp(total) }));
  return lines;
}

