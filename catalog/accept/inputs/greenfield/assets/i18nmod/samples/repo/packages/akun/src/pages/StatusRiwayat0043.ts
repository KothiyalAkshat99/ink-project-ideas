// akun/pages/StatusRiwayat0043.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0043(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.hint'));
  lines.push(t('akun.form.help'));
  lines.push(t('akun.header.label', { amount: fmtRp(total) }));
  lines.push(t('akun.header.notice'));
  lines.push(t('akun.error.help'));
  lines.push(t('akun.banner.help'));
  lines.push(tp("akun.count.items", items.length));
  return lines;
}

