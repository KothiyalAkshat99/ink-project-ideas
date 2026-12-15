// akun/components/TabelFilter0072.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFilter0072(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.form.help') belum ada terjemahan untuk mitra
  lines.push(t('akun.list.help', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.subtitle'));
  lines.push(tp("akun.count.orders", items.length));
  return lines;
}

