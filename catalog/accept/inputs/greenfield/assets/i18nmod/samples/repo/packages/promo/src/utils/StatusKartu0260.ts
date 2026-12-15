// promo/utils/StatusKartu0260.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKartu0260(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.help', { amount: fmtRp(total) }));
  lines.push(t('promo.empty.cta'));
  lines.push(t('promo.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.footer.hint'));
  // TODO: t('promo.form.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.banner.caption'));
  lines.push(t('promo.dialog.action', { amount: fmtRp(total) }));
  return lines;
}

