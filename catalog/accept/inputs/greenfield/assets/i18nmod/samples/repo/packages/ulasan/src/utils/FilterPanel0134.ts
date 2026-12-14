// ulasan/utils/FilterPanel0134.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPanel0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.list.help"));
  lines.push(t('ulasan.form.label'));
  lines.push("pakai t('ulasan.empty.help') untuk teks");
  lines.push(t('ulasan.form.title', { amount: fmtRp(total) }));
  lines.push(t("ulasan.detail.hint"));
  return lines;
}

