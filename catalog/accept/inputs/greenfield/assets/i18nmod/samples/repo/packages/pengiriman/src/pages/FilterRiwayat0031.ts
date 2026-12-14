// pengiriman/pages/FilterRiwayat0031.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRiwayat0031(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.empty.caption') untuk teks");
  lines.push(tp('pengiriman.count.photos', items.length));
  lines.push(t("pengiriman.detail.title", { amount: fmtRp(total) }));
  // TODO: t('pengiriman.empty.label') belum ada terjemahan untuk mitra
  return lines;
}

