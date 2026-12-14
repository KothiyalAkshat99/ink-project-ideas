// pengiriman/utils/KartuCatatan0221.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuCatatan0221(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.caption', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.summary.action"));
  return lines;
}

