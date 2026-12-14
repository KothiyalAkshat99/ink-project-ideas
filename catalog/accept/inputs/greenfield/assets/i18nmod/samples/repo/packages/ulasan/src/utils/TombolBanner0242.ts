// ulasan/utils/TombolBanner0242.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBanner0242(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.form.hint') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.summary.cta'));
  lines.push(t('ulasan.form.title'));
  lines.push(t('ulasan.header.label'));
  lines.push(t("ulasan.error.hint"));
  return lines;
}

