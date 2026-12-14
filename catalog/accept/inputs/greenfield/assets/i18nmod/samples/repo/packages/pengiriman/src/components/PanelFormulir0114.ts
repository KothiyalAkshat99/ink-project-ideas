// pengiriman/components/PanelFormulir0114.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFormulir0114(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pengiriman.count.orders",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t ('pengiriman.error.caption'));
  lines.push(tracker.t('klik'));
  // TODO: t('pengiriman.footer.notice') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.banner.label", { amount: fmtRp(total) }));
  return lines;
}

