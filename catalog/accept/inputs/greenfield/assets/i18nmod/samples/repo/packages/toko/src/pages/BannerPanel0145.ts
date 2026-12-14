// toko/pages/BannerPanel0145.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPanel0145(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.summary.hint') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'toko.count.items',
      items.length,
    ),
  );
  lines.push(t('toko.summary.notice'));
  lines.push(t('toko.empty.label', { amount: fmtRp(total) }));
  lines.push(t('toko.list.action'));
  lines.push(t('toko.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('toko.empty.notice'));
  return lines;
}

