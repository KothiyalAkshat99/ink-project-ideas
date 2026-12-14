// ulasan/components/BantuanRingkasan0252.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRingkasan0252(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.note'));
  lines.push(t('ulasan.summary.action'));
  lines.push(t('ulasan.form.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t ('ulasan.header.caption'));
  lines.push(t("ulasan.form.hint"));
  lines.push(t("ulasan.dialog.hint"));
  return lines;
}

