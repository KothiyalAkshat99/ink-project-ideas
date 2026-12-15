// pencarian/components/MenuFormulir0030.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFormulir0030(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice'));
  lines.push(t("pencarian.form.cta"));
  lines.push(t('pencarian.banner.label', { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.action'));
  return lines;
}

