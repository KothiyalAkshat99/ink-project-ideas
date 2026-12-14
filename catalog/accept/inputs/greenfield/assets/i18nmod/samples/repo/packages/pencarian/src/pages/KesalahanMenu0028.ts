// pencarian/pages/KesalahanMenu0028.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanMenu0028(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.header.subtitle"));
  lines.push(t ('pencarian.error.caption'));
  lines.push(t('pencarian.header.hint'));
  lines.push(t('pencarian.banner.help', { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.cta'));
  lines.push(t('pencarian.form.action'));
  lines.push(t('pencarian.empty.hint'));
  return lines;
}

