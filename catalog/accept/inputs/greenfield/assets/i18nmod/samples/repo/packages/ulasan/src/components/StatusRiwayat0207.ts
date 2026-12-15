// ulasan/components/StatusRiwayat0207.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0207(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.subtitle'));
  lines.push(t('ulasan.banner.notice'));
  lines.push(t("ulasan.header.action"));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.error.hint'));
  return lines;
}

