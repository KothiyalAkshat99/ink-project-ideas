// pencarian/pages/DaftarFormulir0385.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFormulir0385(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.notice'));
  lines.push(t('pencarian.detail.cta'));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t("pencarian.list.help"));
  lines.push(t("pencarian.error.action"));
  lines.push(t ('pencarian.dialog.caption'));
  return lines;
}

