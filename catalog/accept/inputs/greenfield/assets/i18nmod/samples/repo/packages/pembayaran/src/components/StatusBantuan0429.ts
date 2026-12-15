// pembayaran/components/StatusBantuan0429.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0429(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.form.subtitle"));
  lines.push(
    tp(
      "pembayaran.count.items",
      items.length,
    ),
  );
  return lines;
}

