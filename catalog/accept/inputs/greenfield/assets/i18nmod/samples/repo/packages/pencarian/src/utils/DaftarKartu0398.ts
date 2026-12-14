// pencarian/utils/DaftarKartu0398.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.action'));
  lines.push(t("pencarian.list.action", { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.hint'));
  return lines;
}

