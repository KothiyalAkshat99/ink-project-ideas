// pencarian/components/DetailMenu0405.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailMenu0405(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.footer.action"));
  lines.push(t('pencarian.form.help', { amount: fmtRp(total) }));
  // TODO: t('pencarian.error.label') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.banner.note', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.subtitle'));
  lines.push(t('pencarian.empty.caption'));
  return lines;
}

