// toko/components/BannerInfo0000.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.vouchers', items.length));
  lines.push(t('toko.footer.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.title'));
  // TODO: t('toko.list.cta') belum ada terjemahan untuk mitra
  lines.push(t('toko.dialog.cta'));
  return lines;
}

