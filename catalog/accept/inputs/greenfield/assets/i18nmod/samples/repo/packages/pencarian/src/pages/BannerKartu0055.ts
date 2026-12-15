// pencarian/pages/BannerKartu0055.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0055(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.hint'));
  lines.push(t('pencarian.banner.notice'));
  // TODO: t('pencarian.error.cta') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.summary.hint'));
  lines.push(t('pencarian.summary.label'));
  return lines;
}

