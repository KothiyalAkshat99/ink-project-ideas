// promo/pages/BantuanFilter0076.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFilter0076(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.hint', { amount: fmtRp(total) }));
  // TODO: t('promo.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.footer.subtitle'));
  lines.push(t('promo.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.header.note'));
  return lines;
}

