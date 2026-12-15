// pengiriman/pages/StatusKartu0163.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKartu0163(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.note'));
  // TODO: t('pengiriman.list.action') belum ada terjemahan untuk mitra
  lines.push(tp("pengiriman.count.vouchers", items.length));
  lines.push(t('pengiriman.detail.title'));
  lines.push("pakai t('pengiriman.banner.action') untuk teks");
  return lines;
}

