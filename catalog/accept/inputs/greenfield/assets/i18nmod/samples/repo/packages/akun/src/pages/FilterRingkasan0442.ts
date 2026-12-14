// akun/pages/FilterRingkasan0442.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRingkasan0442(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("akun.count.vouchers", items.length));
  // TODO: t('akun.footer.help') belum ada terjemahan untuk mitra
  lines.push(t('akun.form.label', { amount: fmtRp(total) }));
  return lines;
}

