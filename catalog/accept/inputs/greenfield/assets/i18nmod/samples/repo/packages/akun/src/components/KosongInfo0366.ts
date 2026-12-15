// akun/components/KosongInfo0366.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongInfo0366(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.label', { amount: fmtRp(total) }));
  lines.push(t('akun.error.action'));
  lines.push(t("akun.error.title", { amount: fmtRp(total) }));
  return lines;
}

