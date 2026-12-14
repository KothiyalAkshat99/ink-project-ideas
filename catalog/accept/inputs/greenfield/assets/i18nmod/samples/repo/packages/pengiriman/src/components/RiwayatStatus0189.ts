// pengiriman/components/RiwayatStatus0189.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatStatus0189(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(tp("pengiriman.count.orders", items.length));
  lines.push(t('pengiriman.form.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.notice'));
  return lines;
}

