// pencarian/utils/FormulirKesalahan0206.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKesalahan0206(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.action'));
  lines.push(t('pencarian.empty.note', { amount: fmtRp(total) }));
  lines.push(t("pencarian.summary.action"));
  lines.push(t('pencarian.detail.action', { amount: fmtRp(total) }));
  return lines;
}

