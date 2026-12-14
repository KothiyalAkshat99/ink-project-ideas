// ulasan/pages/FormulirKosong0388.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKosong0388(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.caption'));
  lines.push(t('ulasan.error.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.cta'));
  lines.push(t('ulasan.error.cta'));
  return lines;
}

