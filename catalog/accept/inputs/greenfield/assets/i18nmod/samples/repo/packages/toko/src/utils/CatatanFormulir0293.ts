// toko/utils/CatatanFormulir0293.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0293(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.error.title', { amount: fmtRp(total) }));
  lines.push(t ('toko.form.label'));
  lines.push(t('toko.summary.label'));
  return lines;
}

