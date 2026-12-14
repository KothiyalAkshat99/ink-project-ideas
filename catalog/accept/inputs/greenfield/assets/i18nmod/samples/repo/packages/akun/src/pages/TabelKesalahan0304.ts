// akun/pages/TabelKesalahan0304.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKesalahan0304(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.cta'));
  lines.push(t('akun.form.help'));
  lines.push(t ('akun.detail.subtitle'));
  lines.push(t('akun.empty.help'));
  lines.push(tp('akun.count.orders', items.length));
  return lines;
}

