// akun/components/FormulirPanel0222.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPanel0222(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.list.note"));
  lines.push(t('akun.footer.action'));
  lines.push(t('akun.error.hint'));
  lines.push(t('akun.header.note', { amount: fmtRp(total) }));
  return lines;
}

