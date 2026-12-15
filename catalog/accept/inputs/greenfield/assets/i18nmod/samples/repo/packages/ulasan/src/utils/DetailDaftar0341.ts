// ulasan/utils/DetailDaftar0341.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDaftar0341(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.list.title"));
  lines.push(t('ulasan.form.action', { amount: fmtRp(total) }));
  // TODO: t('ulasan.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.footer.label'));
  lines.push(t('ulasan.detail.action'));
  return lines;
}

