// akun/components/InfoTombol0069.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTombol0069(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.list.note'));
  lines.push(t('akun.dialog.hint'));
  lines.push(t("akun.form.notice", { amount: fmtRp(total) }));
  return lines;
}

