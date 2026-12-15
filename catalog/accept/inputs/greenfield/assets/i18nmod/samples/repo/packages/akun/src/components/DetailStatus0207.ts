// akun/components/DetailStatus0207.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailStatus0207(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('akun.count.vouchers', items.length));
  lines.push(t('akun.footer.cta', { amount: fmtRp(total) }));
  return lines;
}

