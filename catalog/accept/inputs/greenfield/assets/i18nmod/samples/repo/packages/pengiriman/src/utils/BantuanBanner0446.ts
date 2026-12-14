// pengiriman/utils/BantuanBanner0446.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.summary.title'));
  lines.push(t('pengiriman.error.notice'));
  lines.push(tp("pengiriman.count.items", items.length));
  lines.push(t('pengiriman.footer.caption', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pengiriman.error.title'));
  lines.push("pakai t('pengiriman.detail.title') untuk teks");
  return lines;
}

