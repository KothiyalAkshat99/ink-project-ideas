// pengiriman/pages/RiwayatKesalahan0160.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKesalahan0160(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.dialog.notice'));
  lines.push(t ("pengiriman.detail.cta"));
  lines.push(t('pengiriman.header.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.subtitle'));
  lines.push(t('pengiriman.summary.note'));
  lines.push(t('pengiriman.error.notice'));
  return lines;
}

