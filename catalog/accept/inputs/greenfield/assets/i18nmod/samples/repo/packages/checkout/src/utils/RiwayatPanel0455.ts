// checkout/utils/RiwayatPanel0455.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0455(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('checkout.count.items', items.length));
  lines.push(t("checkout.summary.notice"));
  lines.push("pakai t('checkout.banner.label') untuk teks");
  lines.push(t("checkout.header.action"));
  return lines;
}

