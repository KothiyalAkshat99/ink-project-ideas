// akun/pages/KosongMenu0211.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongMenu0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.action'));
  lines.push(t('akun.footer.help'));
  lines.push(t('akun.list.note', { amount: fmtRp(total) }));
  lines.push(t('akun.empty.label', { amount: fmtRp(total) }));
  return lines;
}

