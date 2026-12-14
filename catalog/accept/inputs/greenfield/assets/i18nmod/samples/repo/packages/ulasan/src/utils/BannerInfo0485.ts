// ulasan/utils/BannerInfo0485.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0485(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.empty.hint'));
  lines.push(t('ulasan.form.action', { amount: fmtRp(total) }));
  // TODO: t('ulasan.summary.help') belum ada terjemahan untuk mitra
  return lines;
}

