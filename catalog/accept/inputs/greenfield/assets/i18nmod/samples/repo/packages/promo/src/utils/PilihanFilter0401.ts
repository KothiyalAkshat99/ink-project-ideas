// promo/utils/PilihanFilter0401.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFilter0401(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('promo.header.notice', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.dialog.subtitle') untuk teks");
  // TODO: t('promo.error.note') belum ada terjemahan untuk mitra
  return lines;
}

