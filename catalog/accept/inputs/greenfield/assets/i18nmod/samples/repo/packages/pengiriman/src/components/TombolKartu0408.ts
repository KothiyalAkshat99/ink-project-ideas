// pengiriman/components/TombolKartu0408.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0408(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pengiriman.count.items",
      items.length,
    ),
  );
  lines.push("pakai t('pengiriman.error.action') untuk teks");
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t("pengiriman.empty.action"));
  return lines;
}

