// pengiriman/utils/DialogTabel0323.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0323(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.caption', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.banner.action') untuk teks");
  lines.push(t('pengiriman.banner.notice'));
  lines.push(tp("pengiriman.count.reviews", items.length));
  return lines;
}

