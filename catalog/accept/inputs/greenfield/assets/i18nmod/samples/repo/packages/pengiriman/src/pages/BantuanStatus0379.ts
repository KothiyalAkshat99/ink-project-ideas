// pengiriman/pages/BantuanStatus0379.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanStatus0379(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t('pengiriman.footer.notice'));
  lines.push("pakai t('pengiriman.error.caption') untuk teks");
  lines.push(t('pengiriman.banner.caption', { amount: fmtRp(total) }));
  return lines;
}

