// pengiriman/pages/PanelMenu0190.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelMenu0190(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.dialog.cta", { amount: fmtRp(total) }));
  // TODO: t('pengiriman.error.note') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.error.note"));
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push(tp("pengiriman.count.items", items.length));
  lines.push(
    tp(
      'pengiriman.count.reviews',
      items.length,
    ),
  );
  return lines;
}

