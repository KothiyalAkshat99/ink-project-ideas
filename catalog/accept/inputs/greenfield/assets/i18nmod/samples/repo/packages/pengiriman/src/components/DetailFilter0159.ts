// pengiriman/components/DetailFilter0159.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailFilter0159(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.empty.help", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.action', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.action'));
  return lines;
}

