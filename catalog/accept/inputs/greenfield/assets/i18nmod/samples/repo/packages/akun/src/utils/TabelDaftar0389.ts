// akun/utils/TabelDaftar0389.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDaftar0389(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.form.notice"));
  lines.push(t('akun.error.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.empty.action', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.orders', items.length));
  return lines;
}

