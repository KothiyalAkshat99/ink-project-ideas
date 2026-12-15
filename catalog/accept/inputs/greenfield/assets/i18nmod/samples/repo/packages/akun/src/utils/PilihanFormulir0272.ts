// akun/utils/PilihanFormulir0272.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0272(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.note', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.help', { amount: fmtRp(total) }));
  return lines;
}

