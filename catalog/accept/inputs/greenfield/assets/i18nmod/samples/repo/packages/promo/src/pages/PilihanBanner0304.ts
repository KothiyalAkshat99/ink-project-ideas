// promo/pages/PilihanBanner0304.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0304(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.note'));
  lines.push(t('promo.form.subtitle', { amount: fmtRp(total) }));
  // TODO: t('promo.dialog.notice') belum ada terjemahan untuk mitra
  return lines;
}

