// pengiriman/utils/FormulirFilter0218.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0218(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.notice'));
  lines.push(t('pengiriman.header.help'));
  lines.push(t("pengiriman.empty.label"));
  lines.push(t('pengiriman.empty.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.caption', { amount: fmtRp(total) }));
  return lines;
}

