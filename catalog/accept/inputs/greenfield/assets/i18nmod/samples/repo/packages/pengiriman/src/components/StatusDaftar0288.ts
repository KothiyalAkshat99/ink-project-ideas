// pengiriman/components/StatusDaftar0288.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDaftar0288(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.cta'));
  lines.push(t('pengiriman.empty.action'));
  lines.push(t('pengiriman.form.hint'));
  lines.push(t('pengiriman.header.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.caption'));
  lines.push(t('pengiriman.form.help'));
  return lines;
}

