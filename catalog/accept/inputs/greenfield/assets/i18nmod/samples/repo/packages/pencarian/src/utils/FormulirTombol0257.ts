// pencarian/utils/FormulirTombol0257.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTombol0257(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.action', { amount: fmtRp(total) }));
  // TODO: t('pencarian.dialog.label') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.form.help', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.cta'));
  lines.push(t('pencarian.banner.title', { amount: fmtRp(total) }));
  return lines;
}

