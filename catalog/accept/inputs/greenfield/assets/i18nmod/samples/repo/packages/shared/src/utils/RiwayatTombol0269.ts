// shared/utils/RiwayatTombol0269.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTombol0269(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("shared.count.vouchers", items.length));
  lines.push(t('shared.form.label', { amount: fmtRp(total) }));
  return lines;
}

