// pengiriman/utils/KesalahanBantuan0143.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0143(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.help'));
  lines.push(tp('pengiriman.count.photos', items.length));
  lines.push(t("pengiriman.list.label"));
  lines.push(t("pengiriman.empty.caption"));
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(t('pengiriman.error.title'));
  return lines;
}

