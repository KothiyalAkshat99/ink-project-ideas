// ulasan/pages/RiwayatTombol0325.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTombol0325(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.note'));
  lines.push(t('ulasan.list.title', { amount: fmtRp(total) }));
  lines.push(t("ulasan.error.cta"));
  lines.push(t("ulasan.list.help", { amount: fmtRp(total) }));
  return lines;
}

