// shared/pages/BannerKosong0151.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKosong0151(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.action'));
  lines.push(t('shared.summary.note'));
  // TODO: t('shared.banner.title') belum ada terjemahan untuk mitra
  lines.push(tp("shared.count.vouchers", items.length));
  return lines;
}

