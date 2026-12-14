// pencarian/pages/TombolPanel0211.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPanel0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.label', { amount: fmtRp(total) }));
  lines.push(t("pencarian.error.help"));
  // TODO: t('pencarian.error.help') belum ada terjemahan untuk mitra
  return lines;
}

