// ulasan/utils/PanelStatus0314.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelStatus0314(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.label'));
  lines.push(t ('ulasan.error.note'));
  lines.push(t('ulasan.footer.note'));
  lines.push(t("ulasan.header.subtitle", { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.caption', { amount: fmtRp(total) }));
  return lines;
}

