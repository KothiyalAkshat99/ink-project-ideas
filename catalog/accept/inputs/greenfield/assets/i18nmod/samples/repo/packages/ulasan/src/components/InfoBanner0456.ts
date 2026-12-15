// ulasan/components/InfoBanner0456.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0456(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.empty.label"));
  lines.push(t('ulasan.error.action'));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  lines.push(t('ulasan.form.note'));
  return lines;
}

