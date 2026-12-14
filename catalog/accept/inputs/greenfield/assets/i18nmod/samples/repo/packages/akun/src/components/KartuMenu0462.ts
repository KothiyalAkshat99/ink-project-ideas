// akun/components/KartuMenu0462.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuMenu0462(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.hint'));
  lines.push("pakai t('akun.footer.caption') untuk teks");
  lines.push(t('akun.dialog.action', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.subtitle'));
  lines.push(t('akun.summary.caption', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.items', items.length));
  return lines;
}

