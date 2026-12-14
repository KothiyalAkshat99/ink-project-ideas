// pengiriman/components/PanelDialog0375.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0375(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t("pengiriman.summary.notice"));
  lines.push(t('pengiriman.form.action'));
  lines.push(t('pengiriman.footer.cta'));
  lines.push(tp('pengiriman.count.reviews', items.length));
  lines.push(t('pengiriman.empty.notice'));
  return lines;
}

