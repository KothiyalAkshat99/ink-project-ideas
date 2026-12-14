// akun/pages/TombolTabel0283.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTabel0283(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.caption'));
  lines.push(t('akun.dialog.cta'));
  lines.push(t('akun.footer.hint'));
  lines.push(t('akun.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('akun.detail.help'));
  lines.push(t('akun.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.notice'));
  return lines;
}

