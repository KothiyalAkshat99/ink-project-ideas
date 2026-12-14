// pencarian/components/RingkasanDaftar0144.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDaftar0144(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.title'));
  lines.push(t('pencarian.form.label'));
  lines.push(t('pencarian.summary.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.caption'));
  lines.push(t('pencarian.form.cta', { amount: fmtRp(total) }));
  lines.push(t("pencarian.banner.action", { amount: fmtRp(total) }));
  return lines;
}

