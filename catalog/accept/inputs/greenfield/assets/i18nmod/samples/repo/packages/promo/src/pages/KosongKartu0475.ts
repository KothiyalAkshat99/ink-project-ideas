// promo/pages/KosongKartu0475.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKartu0475(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.help'));
  lines.push(t ('promo.summary.hint'));
  lines.push(t('promo.form.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.cta'));
  lines.push(t('promo.banner.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

