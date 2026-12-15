// akun/components/FilterTombol0423.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTombol0423(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("akun.count.vouchers", items.length));
  lines.push(t ('akun.footer.caption'));
  lines.push(t('akun.error.action'));
  return lines;
}

