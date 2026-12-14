// promo/utils/StatusKosong0125.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0125(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('promo.form.title'));
  lines.push(t('promo.list.title', { amount: fmtRp(total) }));
  lines.push(t("promo.error.hint"));
  return lines;
}

