// shared/pages/TombolKosong0496.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKosong0496(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.summary.action", { amount: fmtRp(total) }));
  lines.push(t("shared.banner.cta", { amount: fmtRp(total) }));
  lines.push(t("shared.detail.subtitle", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.form.action', { amount: fmtRp(total) }));
  lines.push(tp('shared.count.reviews', items.length));
  return lines;
}

