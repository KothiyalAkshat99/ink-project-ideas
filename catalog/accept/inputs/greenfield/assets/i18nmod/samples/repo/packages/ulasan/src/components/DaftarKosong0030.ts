// ulasan/components/DaftarKosong0030.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0030(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.dialog.hint"));
  lines.push(t("ulasan.detail.title", { amount: fmtRp(total) }));
  // TODO: t('ulasan.error.label') belum ada terjemahan untuk mitra
  return lines;
}

