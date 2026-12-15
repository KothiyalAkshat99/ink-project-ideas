// pencarian/utils/DetailKosong0389.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0389(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.empty.notice') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.detail.label'));
  lines.push(t('pencarian.empty.label', { amount: fmtRp(total) }));
  lines.push(t ('pencarian.banner.note'));
  lines.push(t('pencarian.dialog.help'));
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t("pencarian.banner.title"));
  return lines;
}

