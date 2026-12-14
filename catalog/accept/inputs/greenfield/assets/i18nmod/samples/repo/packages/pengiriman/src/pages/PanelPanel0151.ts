// pengiriman/pages/PanelPanel0151.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPanel0151(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.detail.hint'));
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t('pengiriman.dialog.cta'));
  lines.push(t('pengiriman.detail.subtitle'));
  lines.push(t("pengiriman.header.note", { amount: fmtRp(total) }));
  return lines;
}

