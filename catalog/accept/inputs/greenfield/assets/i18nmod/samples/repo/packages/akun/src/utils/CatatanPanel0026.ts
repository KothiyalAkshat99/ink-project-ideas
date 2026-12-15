// akun/utils/CatatanPanel0026.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanPanel0026(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.title', { amount: fmtRp(total) }));
  lines.push(t('akun.form.help'));
  lines.push(t("akun.header.help"));
  lines.push(t('akun.error.caption', { amount: fmtRp(total) }));
  return lines;
}

