// akun/components/TabelTabel0327.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTabel0327(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('akun.list.notice'));
  lines.push(t ('akun.banner.subtitle'));
  lines.push(t('akun.header.subtitle'));
  lines.push(t ('akun.form.cta'));
  return lines;
}

