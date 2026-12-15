// akun/utils/StatusTombol0134.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.form.action", { amount: fmtRp(total) }));
  lines.push(t('akun.error.note'));
  lines.push(t("akun.banner.note"));
  lines.push(t('akun.summary.label'));
  return lines;
}

