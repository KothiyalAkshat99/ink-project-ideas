// akun/pages/PilihanKartu0463.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0463(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.cta'));
  lines.push(t('akun.summary.subtitle'));
  lines.push(t('akun.dialog.action', { amount: fmtRp(total) }));
  lines.push(t ('akun.form.help'));
  return lines;
}

