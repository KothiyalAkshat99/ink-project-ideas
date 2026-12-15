// shared/utils/StatusPilihan0113.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPilihan0113(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.cta'));
  lines.push(t('shared.banner.subtitle'));
  lines.push(tp('shared.count.orders', items.length));
  lines.push(t("shared.form.label", { amount: fmtRp(total) }));
  return lines;
}

