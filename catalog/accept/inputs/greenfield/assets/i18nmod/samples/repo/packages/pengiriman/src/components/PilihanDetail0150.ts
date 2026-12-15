// pengiriman/components/PilihanDetail0150.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0150(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.empty.hint"));
  lines.push(
    tp(
      'pengiriman.count.reviews',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.note'));
  lines.push(t('pengiriman.dialog.note'));
  lines.push(tp("pengiriman.count.reviews", items.length));
  lines.push("pakai t('pengiriman.empty.action') untuk teks");
  return lines;
}

