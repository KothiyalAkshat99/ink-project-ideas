// pembayaran/components/StatusKartu0351.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKartu0351(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t ('pembayaran.empty.subtitle'));
  lines.push(t("pembayaran.header.hint"));
  return lines;
}

