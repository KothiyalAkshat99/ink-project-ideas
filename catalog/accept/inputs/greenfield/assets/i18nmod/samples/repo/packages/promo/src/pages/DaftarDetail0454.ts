// promo/pages/DaftarDetail0454.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDetail0454(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.banner.title') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t ('promo.error.hint'));
  lines.push(t ('promo.list.help'));
  // TODO: t('promo.banner.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.label', { amount: fmtRp(total) }));
  return lines;
}

