// ulasan/pages/StatusTabel0073.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTabel0073(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.list.action", { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.cta'));
  lines.push(t('ulasan.summary.cta'));
  lines.push("pakai t('ulasan.header.label') untuk teks");
  lines.push(t('ulasan.summary.notice'));
  return lines;
}

