// pengiriman/components/KosongFilter0306.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFilter0306(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('errors.payment.' + status));
  lines.push(t("pengiriman.error.cta"));
  lines.push(t('pengiriman.footer.action', { amount: fmtRp(total) }));
  return lines;
}

