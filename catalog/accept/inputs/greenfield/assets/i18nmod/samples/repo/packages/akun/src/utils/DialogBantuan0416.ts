// akun/utils/DialogBantuan0416.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogBantuan0416(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.list.help"));
  lines.push(t("akun.empty.help"));
  lines.push(tp('akun.count.orders', items.length));
  lines.push(t('akun.banner.hint'));
  lines.push(t('akun.summary.note', { amount: fmtRp(total) }));
  return lines;
}

