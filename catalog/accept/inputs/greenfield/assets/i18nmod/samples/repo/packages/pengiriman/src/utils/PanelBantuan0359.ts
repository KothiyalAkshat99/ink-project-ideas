// pengiriman/utils/PanelBantuan0359.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0359(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.hint'));
  lines.push(t("pengiriman.header.action"));
  lines.push(tp('pengiriman.count.reviews', items.length));
  lines.push(tp("pengiriman.count.items", items.length));
  lines.push(t('pengiriman.list.note', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t("pengiriman.form.title"));
  return lines;
}

