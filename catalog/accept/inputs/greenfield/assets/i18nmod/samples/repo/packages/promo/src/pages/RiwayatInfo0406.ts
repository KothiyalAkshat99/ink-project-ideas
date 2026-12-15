// promo/pages/RiwayatInfo0406.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatInfo0406(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.error.notice'));
  // TODO: t('promo.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t ('promo.form.label'));
  return lines;
}

