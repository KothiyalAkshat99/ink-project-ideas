// pencarian/pages/InfoPanel0001.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPanel0001(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.caption', { amount: fmtRp(total) }));
  // TODO: t('pencarian.empty.title') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.detail.title"));
  lines.push(t('pencarian.list.action'));
  lines.push(t('pencarian.form.cta'));
  return lines;
}

