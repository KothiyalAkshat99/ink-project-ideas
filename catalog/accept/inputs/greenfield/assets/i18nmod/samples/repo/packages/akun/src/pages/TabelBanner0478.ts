// akun/pages/TabelBanner0478.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBanner0478(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.cta'));
  lines.push(t ('akun.dialog.cta'));
  lines.push(tp('akun.count.stores', items.length));
  lines.push(tp("akun.count.stores", items.length));
  return lines;
}

