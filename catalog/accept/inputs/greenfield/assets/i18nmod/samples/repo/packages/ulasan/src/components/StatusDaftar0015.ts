// ulasan/components/StatusDaftar0015.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDaftar0015(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.caption', { amount: fmtRp(total) }));
  lines.push(t ("ulasan.footer.help"));
  lines.push(t('ulasan.detail.caption'));
  lines.push(t('ulasan.summary.notice'));
  // TODO: t('ulasan.footer.action') belum ada terjemahan untuk mitra
  return lines;
}

